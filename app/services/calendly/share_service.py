import base64
import hmac
import logging
import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe
from typing import cast
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.consultation_entitlement import ConsultationEntitlement
from app.models.purchase_delivery_incident import (
    CALENDLY_SHARE_PROVISIONING_FAILED,
    PurchaseDeliveryIncident,
)
from app.repositories.consultation_entitlement_repository import (
    ConsultationEntitlementRepository,
)
from app.repositories.purchase_delivery_monitoring_repository import (
    latest_incident,
    lock_incident_writes,
)
from app.services.calendly.calendly_api_client import (
    CALENDLY_API_BASE_URL,
    CalendlyAPIError,
    CalendlyResponseValidationError,
    create_share,
    find_share,
    resource_path,
)
from app.services.consultation_entitlement_service import (
    _ensure_utc_aware,
    get_valid_consultation_entitlement_by_token,
)

_CORRELATION = re.compile(r"v1\.([A-Za-z0-9_-]{21}[AQgw])\.([A-Za-z0-9_-]{43})")
logger = logging.getLogger(__name__)


def share_name(reference: str) -> str:
    return f"SmartBudget Consultation:{reference}"


def correlation_reference(value: str | None) -> str | None:
    match = _CORRELATION.fullmatch(value) if isinstance(value, str) else None
    return match[1] if match else None


def signed_correlation(share_uri: str, reference: str) -> str:
    secret = settings.SECRET_KEY
    if not secret.strip():
        raise CalendlyAPIError("Consultation booking signing is unavailable.")
    message = f"smartbudgetsite:calendly-share:v1\n{share_uri}\n{reference}"
    digest = hmac.digest(secret.encode("utf-8"), message.encode("utf-8"), "sha256")
    tag = base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
    return f"v1.{reference}.{tag}"


def valid_correlation(value: str | None, entitlement: ConsultationEntitlement) -> bool:
    reference = correlation_reference(value)
    if (
        value is None
        or not reference
        or reference != entitlement.provisioning_reference
        or not entitlement.calendly_share_uri
        or not settings.SECRET_KEY.strip()
    ):
        return False
    return hmac.compare_digest(
        value, signed_correlation(entitlement.calendly_share_uri, reference)
    )


def _share_url(url: object) -> str:
    if (
        not isinstance(url, str)
        or len(url) > 2048
        or re.search(r"[\x00-\x20\\\x7f]", url)
    ):
        raise ValueError("Invalid Share URL.")
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.netloc != "calendly.com"
        or not parts.path.startswith("/d/")
    ):
        raise ValueError("Invalid Share URL.")
    return url


def _booking_redirect(entitlement: ConsultationEntitlement) -> str:
    share_uri = entitlement.calendly_share_uri
    reference = entitlement.provisioning_reference
    if not share_uri or not reference:
        raise CalendlyAPIError("Persisted Calendly Share is unavailable.")
    resource_path(share_uri, "shares")
    parts = urlsplit(_share_url(entitlement.calendly_booking_url))
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if key != "utm_content"
    ]
    query.append(
        (
            "utm_content",
            signed_correlation(share_uri, reference),
        )
    )
    return urlunsplit(parts._replace(query=urlencode(query)))


def recover_share(event_type: str, marker: str, claimed_at: datetime) -> dict:
    return find_share(
        event_type,
        marker,
        earliest=(claimed_at - timedelta(minutes=2)).isoformat(),
        latest=(datetime.now(UTC) + timedelta(minutes=2)).isoformat(),
    )


def share_details(
    resource: dict, event_type: str, expected_name: str
) -> tuple[str, str]:
    uri = resource.get("uri")
    resource_path(uri, "shares")
    override = resource.get("share_override")
    links = resource.get("scheduling_links")
    if (
        resource.get("status") != "active"
        or not isinstance(override, dict)
        or override.get("name") != expected_name
        or not isinstance(links, list)
    ):
        raise CalendlyAPIError("Calendly Share is unavailable.")
    urls = [
        item.get("booking_url")
        for item in links
        if isinstance(item, dict)
        and item.get("owner") == event_type
        and item.get("owner_type") == "EventType"
    ]
    if len(urls) != 1:
        raise CalendlyAPIError("Calendly Share link is ambiguous.")
    # resource_path already validated the provider URI as a string.
    return cast(str, uri), _share_url(urls[0])


@dataclass(frozen=True)
class _ShareAttempt:
    sale_id: int
    entitlement_id: int
    started_at: datetime
    reusing_share: bool


def _lock_booking(db: Session, booking_token: str) -> ConsultationEntitlement:
    ConsultationEntitlementRepository.lock_owner_and_entitlement(
        db, ConsultationEntitlement.booking_token, booking_token
    )
    return get_valid_consultation_entitlement_by_token(db, booking_token)


def _attempt_incident(
    db: Session, attempt: _ShareAttempt
) -> PurchaseDeliveryIncident | None:
    return latest_incident(
        db,
        sale_id=attempt.sale_id,
        subject_id=attempt.entitlement_id,
        kind=CALENDLY_SHARE_PROVISIONING_FAILED,
    )


def _finish_booking_attempt(
    db: Session, booking_token: str, attempt: _ShareAttempt
) -> str:
    try:
        with db.begin():
            lock_incident_writes(db)
            entitlement = _lock_booking(db, booking_token)
            if (
                entitlement.id != attempt.entitlement_id
                or entitlement.sale_item.sale_id != attempt.sale_id
            ):
                raise CalendlyResponseValidationError(
                    "Consultation entitlement changed during provisioning."
                )
            redirect = _booking_redirect(entitlement)
            incident = _attempt_incident(db, attempt)
            if incident is not None and incident.resolved_at is None:
                incident.resolved_at = datetime.now(UTC)
        return redirect
    except SQLAlchemyError:
        logger.error(
            "Calendly Share incident resolution check failed for Sale %s and consultation entitlement %s",
            attempt.sale_id,
            attempt.entitlement_id,
        )
        raise


def _record_share_failure(
    db: Session,
    booking_token: str,
    attempt: _ShareAttempt,
    error: CalendlyAPIError | ValueError,
) -> None:
    try:
        with db.begin():
            lock_incident_writes(db)
            entitlement = _lock_booking(db, booking_token)
            if (
                entitlement.id != attempt.entitlement_id
                or entitlement.sale_item.sale_id != attempt.sale_id
            ):
                return
            incident = _attempt_incident(db, attempt)
            ordinary_provider_failure = (
                isinstance(error, CalendlyAPIError)
                and not isinstance(error, CalendlyResponseValidationError)
                and error.outcome != "provider_conflict"
            )
            if ordinary_provider_failure:
                if (
                    incident is not None
                    and incident.resolved_at is not None
                    and _ensure_utc_aware(incident.resolved_at) >= attempt.started_at
                ):
                    return
                if not attempt.reusing_share and entitlement.calendly_share_uri:
                    try:
                        _booking_redirect(entitlement)
                    except (CalendlyAPIError, ValueError):
                        pass
                    else:
                        return
            now = datetime.now(UTC)
            if incident is not None and incident.resolved_at is None:
                incident.last_observed_at = now
            else:
                db.add(
                    PurchaseDeliveryIncident(
                        sale_id=attempt.sale_id,
                        subject_id=attempt.entitlement_id,
                        kind=CALENDLY_SHARE_PROVISIONING_FAILED,
                        severity="error",
                        requires_operator=False,
                        first_detected_at=now,
                        last_observed_at=now,
                    )
                )
    except HTTPException:
        # Eligibility may have changed while Calendly was being contacted.
        return
    except SQLAlchemyError:
        logger.error(
            "Calendly Share incident recording failed for Sale %s and consultation entitlement %s",
            attempt.sale_id,
            attempt.entitlement_id,
        )


def _verified_share(resource: dict, event_type: str, marker: str) -> tuple[str, str]:
    try:
        return share_details(resource, event_type, marker)
    except (CalendlyAPIError, ValueError):
        raise CalendlyResponseValidationError(
            "Calendly Share response could not be verified."
        ) from None


def _request_share(
    create: bool, event_type: str, marker: str, claimed_at: datetime
) -> tuple[str, str]:
    if create:
        try:
            return _verified_share(create_share(event_type, marker), event_type, marker)
        except (CalendlyAPIError, ValueError) as create_error:
            try:
                return _verified_share(
                    recover_share(event_type, marker, claimed_at), event_type, marker
                )
            except CalendlyAPIError:
                if (
                    isinstance(
                        create_error, (CalendlyResponseValidationError, ValueError)
                    )
                    or create_error.outcome == "provider_conflict"
                ):
                    raise CalendlyResponseValidationError(
                        "Calendly Share response could not be verified."
                    ) from None
                raise
    return _verified_share(
        recover_share(event_type, marker, claimed_at), event_type, marker
    )


def provision_booking_share(db: Session, booking_token: str) -> str:
    if not settings.SECRET_KEY.strip():
        raise CalendlyAPIError("Consultation booking signing is unavailable.")
    attempt = None
    try:
        claim = None
        with db.begin():
            entitlement = _lock_booking(db, booking_token)
            attempt = _ShareAttempt(
                entitlement.sale_item.sale_id,
                entitlement.id,
                datetime.now(UTC),
                bool(entitlement.calendly_share_uri),
            )
            if not attempt.reusing_share:
                if not settings.CALENDLY_PERSONAL_ACCESS_TOKEN:
                    raise CalendlyAPIError("Calendly access is unavailable.")
                claimed_at = entitlement.provisioning_claimed_at
                create = claimed_at is None
                if claimed_at is None:
                    event_type = CALENDLY_API_BASE_URL + resource_path(
                        settings.CALENDLY_CONSULTATION_EVENT_TYPE_URI, "event_types"
                    )
                    entitlement.calendly_event_type_uri = event_type
                    entitlement.provisioning_reference = token_urlsafe(16)
                    claimed_at = datetime.now(UTC)
                    entitlement.provisioning_claimed_at = claimed_at
                else:
                    # The pinned Event Type is written in the same transaction as the claim.
                    event_type = cast(str, entitlement.calendly_event_type_uri)
                reference = entitlement.provisioning_reference
                if not reference:
                    raise CalendlyResponseValidationError(
                        "Calendly Share claim is unavailable."
                    )
                claim = (
                    create,
                    event_type,
                    share_name(reference),
                    _ensure_utc_aware(claimed_at),
                )

        if claim is not None:
            uri, url = _request_share(*claim)
            # Persist the remote identity even if access expired during the API request.
            with db.begin():
                locked = ConsultationEntitlementRepository.lock_owner_and_entitlement(
                    db, ConsultationEntitlement.booking_token, booking_token
                )
                if locked is None:
                    raise CalendlyAPIError("Consultation entitlement is unavailable.")
                if locked.calendly_share_uri and (
                    locked.calendly_share_uri != uri
                    or locked.calendly_booking_url != url
                ):
                    raise CalendlyResponseValidationError(
                        "Calendly Share recovery is ambiguous."
                    )
                if not locked.calendly_share_uri:
                    locked.calendly_share_uri = uri
                    locked.calendly_booking_url = url

        return _finish_booking_attempt(db, booking_token, attempt)
    except (CalendlyAPIError, ValueError) as error:
        if attempt is not None:
            _record_share_failure(db, booking_token, attempt, error)
        raise

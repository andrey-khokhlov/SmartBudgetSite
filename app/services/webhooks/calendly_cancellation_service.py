import re
from datetime import UTC, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.consultation_entitlement import ConsultationEntitlement
from app.models.consultation_entitlement import ConsultationEntitlementStatus as Status
from app.models.enums import PaymentStatus
from app.repositories.consultation_cancellation_notification_repository import (
    cancellation_notification_exists,
    enqueue_cancellation_notification,
)
from app.repositories.consultation_entitlement_repository import (
    ConsultationEntitlementRepository as Repository,
)
from app.schemas.webhooks import NormalizedBookingCanceledEvent
from app.services.calendly.calendly_api_client import (
    CALENDLY_API_BASE_URL,
    CalendlyAPIError,
    get_resource,
    invitee_path,
    resource_path,
)
from app.services.calendly.share_service import correlation_reference, valid_correlation
from app.services.consultation_entitlement_service import _ensure_utc_aware
from app.services.webhooks.payload_normalizers.calendly_payload_normalizer import (
    invitee_created_at,
)
from app.services.webhooks.reconciliation_service import _tracking_reference

RECIPIENT_TYPE = "administrator"
RECIPIENT_REFERENCE = "administrator"
MAX_PREDECESSOR_HOPS = 5
_EMAIL = TypeAdapter(EmailStr)
_URL = re.compile(
    r"(?:(?:https?:)?//|www\.|(?:api\.)?calendly\.com/|calendar\.google\.com/)\S+", re.I
)


class CancellationNotificationConfigurationError(Exception):
    """The qualifying cancellation cannot be queued until the recipient is configured."""


def _linked_entitlement(
    db: Session, event_uri: str, invitee_uri: str
) -> ConsultationEntitlement | None:
    linked = Repository.get_by_provider_event_uri(db, event_uri)
    if linked is not None:
        if (
            linked.booking_provider == "calendly"
            and linked.provider_invitee_uri == invitee_uri
        ):
            return linked
        return None
    ids = Repository.cancellation_target_ids(db, invitee_uri)
    if len(ids) == 1:
        linked = db.get(ConsultationEntitlement, ids[0])
        record = linked.cancellation if linked is not None else None
        if record is not None and (record.event_uri, record.invitee_uri) == (
            event_uri,
            invitee_uri,
        ):
            return linked
    return None


def _verify_owner(
    db: Session, event_path: str, path: str, event_type: str, invitee: dict
) -> ConsultationEntitlement | None:
    event_uri = CALENDLY_API_BASE_URL + event_path
    invitee_uri = CALENDLY_API_BASE_URL + path
    owner = _linked_entitlement(db, event_uri, invitee_uri)
    if owner is not None:
        return owner if owner.calendly_event_type_uri == event_type else None
    if Repository.get_by_provider_event_uri(db, event_uri) is not None:
        return None

    # A final cancellation can arrive before invitee.created has reconciled the booking.
    original = invitee
    successor_path = path
    visited_paths = {path}
    replacement_correlations = []
    try:
        while (old_invitee := original.get("old_invitee")) is not None:
            old_path = invitee_path(old_invitee)
            old_event_path = old_path.rsplit("/invitees/", 1)[0]
            if old_path in visited_paths or len(visited_paths) > MAX_PREDECESSOR_HOPS:
                return None
            visited_paths.add(old_path)
            correlation = _tracking_reference(original)
            if correlation is not None:
                replacement_correlations.append(correlation)
            original = get_resource(old_path)
            if (
                invitee_path(original.get("uri")) != old_path
                or resource_path(original.get("event"), "scheduled_events")
                != old_event_path
                or original.get("status") != "canceled"
                or original.get("rescheduled") is not True
                or invitee_path(original.get("new_invitee")) != successor_path
            ):
                return None
            owner = _linked_entitlement(
                db,
                CALENDLY_API_BASE_URL + old_event_path,
                CALENDLY_API_BASE_URL + old_path,
            )
            if owner is not None:
                older_invitee = original.get("old_invitee")
                if (
                    older_invitee is not None
                    and invitee_path(older_invitee) in visited_paths
                ):
                    return None
                if owner.calendly_event_type_uri == event_type and all(
                    valid_correlation(value, owner)
                    for value in replacement_correlations
                ):
                    return owner
                return None
            if (
                Repository.get_by_provider_event_uri(
                    db, CALENDLY_API_BASE_URL + old_event_path
                )
                is not None
            ):
                return None
            old_event = get_resource(old_event_path)
            if (
                resource_path(old_event.get("uri"), "scheduled_events")
                != old_event_path
                or CALENDLY_API_BASE_URL
                + resource_path(old_event.get("event_type"), "event_types")
                != event_type
            ):
                return None
            successor_path = old_path
    except ValueError:
        return None

    correlation = _tracking_reference(original)
    reference = correlation_reference(correlation)
    created_at = invitee_created_at(original.get("created_at"))
    if not reference or created_at is None:
        return None
    owner = Repository.lock_owner_and_entitlement(
        db, ConsultationEntitlement.provisioning_reference, reference
    )
    if (
        owner is None
        or owner.calendly_event_type_uri != event_type
        or not valid_correlation(correlation, owner)
        or not _ensure_utc_aware(owner.created_at)
        <= created_at
        <= _ensure_utc_aware(owner.expires_at)
    ):
        return None
    current_pair = (owner.provider_event_uri, owner.provider_invitee_uri)
    if current_pair == (event_uri, invitee_uri):
        return owner if owner.booking_provider == "calendly" else None
    if (
        any(current_pair)
        or (owner.cancellation is not None and owner.cancellation.invitee_uri)
        or Repository.get_by_provider_event_uri(db, event_uri) is not None
    ):
        return None
    if owner.status not in {Status.AVAILABLE, Status.EXPIRED} and not (
        owner.status == Status.CANCELLED and owner.cancellation is not None
    ):
        return None
    payment_status = owner.sale_item.sale.payment_status
    if payment_status == PaymentStatus.PAID or (
        owner.cancellation is not None and payment_status == PaymentStatus.REFUNDED
    ):
        if all(valid_correlation(value, owner) for value in replacement_correlations):
            return owner
    return None


def _text(value: object, limit: int) -> str:
    return (
        " ".join(_URL.sub("[link removed]", value.replace("\x00", "")).split())[:limit]
        if isinstance(value, str)
        else ""
    )


def process_booking_cancellation(
    db: Session, event: NormalizedBookingCanceledEvent
) -> bool:
    if event.invitee_status != "canceled" or event.rescheduled or event.new_invitee_uri:
        return False
    try:
        path = invitee_path(event.provider_invitee_uri)
        event_path = resource_path(event.provider_event_uri, "scheduled_events")
        if path.rsplit("/invitees/", 1)[0] != event_path:
            return False
        invitee_uri = CALENDLY_API_BASE_URL + path
        if cancellation_notification_exists(
            db,
            invitee_uri=invitee_uri,
            recipient_type=RECIPIENT_TYPE,
            recipient_reference=RECIPIENT_REFERENCE,
        ):
            return True
        invitee = get_resource(path)
        if (
            invitee_path(invitee.get("uri")) != path
            or resource_path(invitee.get("event"), "scheduled_events") != event_path
            or invitee.get("rescheduled") is True
            or invitee.get("new_invitee")
        ):
            return False
        scheduled = get_resource(event_path)
        if resource_path(scheduled.get("uri"), "scheduled_events") != event_path:
            return False
        event_type = CALENDLY_API_BASE_URL + resource_path(
            scheduled.get("event_type"), "event_types"
        )
    except ValueError:
        return False

    owner = _verify_owner(db, event_path, path, event_type, invitee)
    if owner is None:
        return False
    if invitee.get("status") != "canceled" or scheduled.get("status") != "canceled":
        raise CalendlyAPIError("Calendly cancellation is not yet confirmed.")

    start = invitee_created_at(scheduled.get("start_time"))
    name = _text(invitee.get("name"), 256)
    email = _text(invitee.get("email"), 320)
    if start is None or not name or not email:
        raise CalendlyAPIError("Calendly cancellation details are unavailable.")
    timezone = _text(invitee.get("timezone"), 80) or "UTC"
    utc_time = f"{start:%Y-%m-%d %H:%M} UTC"
    consultation_time = utc_time
    if timezone != "UTC":
        try:
            local = start.astimezone(ZoneInfo(timezone))
            consultation_time = f"{local:%Y-%m-%d %H:%M} ({utc_time})"
        except (ValueError, ZoneInfoNotFoundError):
            timezone = "UTC"
    cancellation = invitee.get("cancellation")
    event_cancellation = scheduled.get("cancellation")
    reason = (
        (
            _text(cancellation.get("reason"), 500)
            if isinstance(cancellation, dict)
            else ""
        )
        or (
            _text(event_cancellation.get("reason"), 500)
            if isinstance(event_cancellation, dict)
            else ""
        )
        or _text(event.reason, 500)
    )
    lines = [
        f"Client: {name}",
        f"Client email: {email}",
        f"Consultation time: {consultation_time}",
        f"Consultation timezone: {timezone}",
        f"Booking reference: Consultation #{owner.id}",
        "Status: Canceled in Calendly",
    ]
    if reason:
        lines.append(f"Cancellation reason: {reason}")
    try:
        recipient_email = _EMAIL.validate_python(
            settings.ADMIN_NOTIFICATION_EMAIL.strip()
        )
    except ValidationError:
        raise CancellationNotificationConfigurationError from None
    enqueue_cancellation_notification(
        db,
        invitee_uri=invitee_uri,
        consultant_reference="founder",
        recipient_type=RECIPIENT_TYPE,
        recipient_reference=RECIPIENT_REFERENCE,
        recipient_email=recipient_email,
        text_body="\n".join(lines),
        now=datetime.now(UTC),
    )
    return True

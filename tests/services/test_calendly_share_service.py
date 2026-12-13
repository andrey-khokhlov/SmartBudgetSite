import re
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from fastapi import HTTPException
from sqlalchemy import event, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.consultation_entitlement import ConsultationEntitlementStatus
from app.models.enums import PaymentStatus
from app.models.purchase_delivery_incident import (
    CALENDLY_SHARE_PROVISIONING_FAILED,
    PurchaseDeliveryIncident,
)
from app.models.purchase_delivery_notification import PurchaseDeliveryNotification
from app.services import purchase_alert_dispatcher_service as dispatcher
from app.services.calendly import calendly_api_client as api
from app.services.calendly import share_service as shares
from app.services.purchase_delivery_monitoring_service import scan_purchase_delivery
from app.services.purchase_delivery_notification_service import (
    materialize_purchase_delivery_notifications,
)
from tests.services.test_consultation_entitlement_service import (
    create_test_consultation_entitlement,
)

EVENT_TYPE = "https://api.calendly.com/event_types/TEST"
SHARE = "https://api.calendly.com/shares/TEST"
BOOKING = "https://calendly.com/d/a-b/consultation?utm_source=test&utm_content=obsolete"


def share_incidents(db):
    with Session(db.get_bind()) as fresh:
        return list(
            fresh.scalars(
                select(PurchaseDeliveryIncident)
                .where(
                    PurchaseDeliveryIncident.kind == CALENDLY_SHARE_PROVISIONING_FAILED
                )
                .order_by(PurchaseDeliveryIncident.id)
            )
        )


def share_resource(marker):
    return {
        "uri": SHARE,
        "status": "active",
        "share_override": {"name": marker},
        "scheduling_links": [
            {"booking_url": BOOKING, "owner": EVENT_TYPE, "owner_type": "EventType"},
        ],
    }


@pytest.fixture
def paid_entitlement(db_session, monkeypatch):
    monkeypatch.setattr(settings, "SECRET_KEY", "secret-for-tests")
    monkeypatch.setattr(settings, "CALENDLY_CONSULTATION_EVENT_TYPE_URI", EVENT_TYPE)
    monkeypatch.setattr(settings, "CALENDLY_PERSONAL_ACCESS_TOKEN", "test-pat")
    entitlement = create_test_consultation_entitlement(db_session)
    db_session.commit()
    db_session.refresh(entitlement)
    token = entitlement.booking_token
    db_session.commit()
    return entitlement, token


def test_create_and_reuse_share_with_pinned_configuration(
    db_session, monkeypatch, paid_entitlement
):
    entitlement, token = paid_entitlement

    def create(method, url, *, json, **kwargs):
        assert (method, url) == ("POST", "https://api.calendly.com/shares")
        return httpx.Response(201, json={"resource": share_resource(json["name"])})

    request = Mock(side_effect=create)
    monkeypatch.setattr(httpx, "request", request)
    target = shares.provision_booking_share(db_session, token)
    monkeypatch.setattr(
        settings, "CALENDLY_CONSULTATION_EVENT_TYPE_URI", EVENT_TYPE + "-OTHER"
    )
    assert shares.provision_booking_share(db_session, token) == target
    db_session.refresh(entitlement)
    request.assert_called_once()
    assert request.call_args.kwargs["json"] == {
        "event_type": EVENT_TYPE,
        "name": f"SmartBudget Consultation:{entitlement.provisioning_reference}",
    }
    assert (entitlement.calendly_share_uri, entitlement.calendly_booking_url) == (
        SHARE,
        BOOKING,
    )
    query = parse_qs(urlsplit(target).query)
    assert query["utm_source"] == ["test"]
    assert len(query["utm_content"][0]) == 69
    assert shares.valid_correlation(query["utm_content"][0], entitlement)
    assert token not in target
    assert entitlement.status == "available"


def test_ambiguous_creation_recovers_without_second_post(
    db_session, monkeypatch, paid_entitlement
):
    entitlement, token = paid_entitlement
    create = Mock(side_effect=api.CalendlyAPIError("timeout"))
    recover = Mock(side_effect=api.CalendlyAPIError("not found yet"))
    monkeypatch.setattr(shares, "create_share", create)
    monkeypatch.setattr(shares, "find_share", recover)
    with pytest.raises(api.CalendlyAPIError):
        shares.provision_booking_share(db_session, token)
    [original] = share_incidents(db_session)
    assert (
        original.resolved_at is None
        and not original.requires_operator
        and original.severity == "error"
    )
    db_session.refresh(entitlement)
    assert entitlement.provisioning_claimed_at is not None
    marker = f"SmartBudget Consultation:{entitlement.provisioning_reference}"
    db_session.commit()
    recover.side_effect = None
    recover.return_value = share_resource(marker)
    monkeypatch.setattr(
        settings, "CALENDLY_CONSULTATION_EVENT_TYPE_URI", EVENT_TYPE + "-OTHER"
    )
    assert shares.provision_booking_share(db_session, token).startswith(
        "https://calendly.com/d/"
    )
    assert recover.call_args.args == (EVENT_TYPE, marker)
    create.assert_called_once()
    assert (entitlement.calendly_share_uri, entitlement.calendly_booking_url) == (
        SHARE,
        BOOKING,
    )
    [resolved] = share_incidents(db_session)
    assert resolved.id == original.id and resolved.resolved_at is not None


def test_create_failure_recovered_within_request_does_not_open_incident(
    db_session, monkeypatch, paid_entitlement
):
    _, token = paid_entitlement
    monkeypatch.setattr(
        shares, "create_share", Mock(side_effect=api.CalendlyAPIError("timeout"))
    )
    monkeypatch.setattr(
        shares, "find_share", lambda _event_type, marker, **_: share_resource(marker)
    )
    assert shares.provision_booking_share(db_session, token).startswith(
        "https://calendly.com/d/"
    )
    assert share_incidents(db_session) == []


def test_share_incident_retains_alert_state_until_verified_reuse(
    db_session, monkeypatch, paid_entitlement
):
    entitlement, token = paid_entitlement
    entitlement_id, sale_id = entitlement.id, entitlement.sale_item.sale_id
    db_session.commit()
    provider_error = api.CalendlyAPIError(f"private provider detail {token}")
    for action in ("create_share", "find_share"):
        monkeypatch.setattr(shares, action, Mock(side_effect=provider_error))
    with pytest.raises(api.CalendlyAPIError):
        shares.provision_booking_share(db_session, token)
    [original] = share_incidents(db_session)
    assert (original.sale_id, original.subject_id) == (sale_id, entitlement_id)
    assert materialize_purchase_delivery_notifications(db_session) == 2
    monkeypatch.setattr(settings, "PURCHASE_ALERT_DELIVERY_ENABLED", True)
    telegram, smtp = Mock(return_value="temporary"), Mock(return_value=None)
    monkeypatch.setattr(dispatcher, "send_telegram_alert", telegram)
    monkeypatch.setattr(dispatcher, "send_smtp_alert", smtp)
    dispatcher.dispatch_purchase_alerts(db_session)
    assert telegram.call_count == smtp.call_count == 1
    for sender in (telegram, smtp):
        alert = sender.call_args.args[0]
        assert (
            f"Sale #{sale_id}" in alert
            and f"Consultation entitlement #{entitlement_id}" in alert
        )
        assert all(
            value not in alert for value in (token, BOOKING, "private provider detail")
        )

    with pytest.raises(api.CalendlyAPIError):
        shares.provision_booking_share(db_session, token)
    [observed] = share_incidents(db_session)
    assert (
        observed.id == original.id
        and observed.last_observed_at > original.last_observed_at
    )
    with Session(db_session.get_bind()) as fresh:
        entries = fresh.scalars(
            select(PurchaseDeliveryNotification).where(
                PurchaseDeliveryNotification.incident_id == original.id
            )
        ).all()
        assert {
            entry.channel: (entry.status, entry.attempt_count) for entry in entries
        } == {
            "smtp": ("delivered", 1),
            "telegram": ("skipped", 1),
        }

    scan_purchase_delivery(db_session)
    assert share_incidents(db_session)[0].resolved_at is None
    # Expiry alone is not proof of recovery.
    expiry = entitlement.expires_at
    db_session.rollback()
    scan_purchase_delivery(
        db_session, now=expiry.replace(tzinfo=UTC) + timedelta(days=1)
    )
    assert share_incidents(db_session)[0].resolved_at is None

    entitlement.calendly_share_uri = SHARE
    entitlement.calendly_booking_url = BOOKING
    db_session.commit()
    assert shares.provision_booking_share(db_session, token).startswith(
        "https://calendly.com/d/"
    )
    assert share_incidents(db_session)[0].resolved_at is not None

    entitlement.calendly_booking_url = "https://unverified.example/d/invalid"
    db_session.commit()
    with pytest.raises(ValueError):
        shares.provision_booking_share(db_session, token)
    first, second = share_incidents(db_session)
    assert first.id == original.id and first.resolved_at is not None
    assert second.id != original.id and second.resolved_at is None


def test_resolved_share_incident_does_not_send_pending_alerts(
    db_session, monkeypatch, paid_entitlement
):
    _, token = paid_entitlement
    monkeypatch.setattr(settings, "PURCHASE_ALERT_DELIVERY_ENABLED", True)
    monkeypatch.setattr(
        shares, "create_share", Mock(side_effect=api.CalendlyAPIError("timeout"))
    )
    recover = Mock(side_effect=api.CalendlyAPIError("not visible"))
    monkeypatch.setattr(shares, "find_share", recover)
    with pytest.raises(api.CalendlyAPIError):
        shares.provision_booking_share(db_session, token)
    assert materialize_purchase_delivery_notifications(db_session) == 2
    recover.side_effect = lambda _event_type, marker, **_: share_resource(marker)
    shares.provision_booking_share(db_session, token)
    telegram, smtp = Mock(), Mock()
    monkeypatch.setattr(dispatcher, "send_telegram_alert", telegram)
    monkeypatch.setattr(dispatcher, "send_smtp_alert", smtp)
    dispatcher.dispatch_purchase_alerts(db_session)
    telegram.assert_not_called()
    smtp.assert_not_called()
    with Session(db_session.get_bind()) as fresh:
        entries = fresh.scalars(select(PurchaseDeliveryNotification)).all()
        assert len(entries) == 2
        assert all(
            row.status == "skipped" and row.skip_reason == "incident_resolved"
            for row in entries
        )


@pytest.mark.parametrize(
    "case", ["unknown", "expired", "refunded", "cancelled", "booked"]
)
def test_ineligible_booking_does_not_open_incident(
    db_session, monkeypatch, paid_entitlement, case
):
    entitlement, token = paid_entitlement
    if case == "unknown":
        token = "unknown-token"
    elif case == "expired":
        entitlement.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    elif case == "refunded":
        entitlement.sale_item.sale.payment_status = PaymentStatus.REFUNDED
    else:
        entitlement.status = ConsultationEntitlementStatus(case)
    db_session.commit()
    create = Mock()
    monkeypatch.setattr(shares, "create_share", create)
    with pytest.raises(HTTPException):
        shares.provision_booking_share(db_session, token)
    create.assert_not_called()
    assert share_incidents(db_session) == []


def test_conflicting_verified_share_remains_actionable(
    db_session, monkeypatch, paid_entitlement
):
    entitlement, token = paid_entitlement
    entitlement_id = entitlement.id
    db_session.commit()

    def create(_event_type, marker):
        assert not db_session.in_transaction()
        with Session(db_session.get_bind()) as fresh, fresh.begin():
            concurrent = fresh.get(type(entitlement), entitlement_id)
            concurrent.calendly_share_uri = SHARE
            concurrent.calendly_booking_url = BOOKING
        conflicting = share_resource(marker)
        conflicting["scheduling_links"][0][
            "booking_url"
        ] = "https://calendly.com/d/other"
        return conflicting

    monkeypatch.setattr(shares, "create_share", create)
    with pytest.raises(api.CalendlyResponseValidationError):
        shares.provision_booking_share(db_session, token)
    [incident] = share_incidents(db_session)
    assert incident.resolved_at is None
    db_session.refresh(entitlement)
    assert entitlement.calendly_booking_url == BOOKING


def test_database_failure_after_create_leaves_claim(
    db_session, monkeypatch, paid_entitlement
):
    _, token = paid_entitlement
    create = Mock(side_effect=lambda event_type, marker: share_resource(marker))
    monkeypatch.setattr(shares, "create_share", create)

    def reject_share_write(session, *_):
        if any(getattr(row, "calendly_share_uri", None) for row in session.dirty):
            raise IntegrityError("write", {}, Exception())

    event.listen(db_session, "before_flush", reject_share_write)
    try:
        with pytest.raises(IntegrityError):
            shares.provision_booking_share(db_session, token)
    finally:
        event.remove(db_session, "before_flush", reject_share_write)
    monkeypatch.setattr(
        shares, "find_share", lambda event_type, marker, **_: share_resource(marker)
    )
    assert shares.provision_booking_share(db_session, token).startswith(
        "https://calendly.com/d/"
    )
    create.assert_called_once()


@pytest.mark.parametrize(
    "invalid", ["uri", "name", "owner", "owner-type", "url", "booked", "expired"]
)
def test_unverified_creation_and_recovery_do_not_persist_a_share(
    db_session,
    monkeypatch,
    paid_entitlement,
    invalid,
):
    entitlement, token = paid_entitlement

    def invalid_resource(event_type, marker, **kwargs):
        resource = share_resource(marker)
        link = resource["scheduling_links"][0]
        if invalid == "uri":
            resource["uri"] = EVENT_TYPE
        elif invalid == "name":
            resource["share_override"]["name"] = marker + "-OTHER"
        elif invalid == "owner":
            link["owner"] = EVENT_TYPE + "-OTHER"
        elif invalid == "owner-type":
            link["owner_type"] = "Share"
        elif invalid == "url":
            link["booking_url"] = "https://other.example/d/consultation"
        else:
            resource["status"] = invalid
        return resource

    create = Mock(side_effect=invalid_resource)
    recover = Mock(side_effect=invalid_resource)
    monkeypatch.setattr(shares, "create_share", create)
    monkeypatch.setattr(shares, "find_share", recover)
    for _ in range(2):
        with pytest.raises((api.CalendlyAPIError, ValueError)):
            shares.provision_booking_share(db_session, token)
    create.assert_called_once()
    assert recover.call_count == 2
    db_session.refresh(entitlement)
    assert entitlement.provisioning_claimed_at is not None
    assert entitlement.calendly_share_uri is None
    [incident] = share_incidents(db_session)
    assert incident.resolved_at is None
    assert entitlement.calendly_booking_url is None


@pytest.mark.parametrize("count", [0, 1, 2])
def test_listing_requires_one_match_across_all_pages(monkeypatch, count):
    visited = []
    marker = f"SmartBudget Consultation:{'A' * 22}"
    candidates = [share_resource(marker)] * count
    monkeypatch.setattr(
        api, "get_resource", lambda path: {"uri": "https://api.calendly.com/users/TEST"}
    )

    def listing(method, path, *, params):
        visited.append(params.copy())
        if "page_token" not in params:
            return {
                "collection": [share_resource(marker + "-OTHER"), *candidates[:1]],
                "pagination": {"next_page_token": "second"},
            }
        return {
            "collection": [
                share_resource(f"SmartBudgetSite:{'A' * 22}"),
                *candidates[1:],
            ],
            "pagination": {"next_page_token": None},
        }

    monkeypatch.setattr(api, "api_request", listing)
    if count == 1:
        assert (
            api.find_share(EVENT_TYPE, marker, earliest="start", latest="end")["uri"]
            == SHARE
        )
    else:
        with pytest.raises(api.CalendlyAPIError):
            api.find_share(EVENT_TYPE, marker, earliest="start", latest="end")
    assert [page.get("page_token") for page in visited] == [None, "second"]
    assert all(page["event_type"] == EVENT_TYPE for page in visited)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_protected_post_requires_csrf_and_redirects(
    client, db_session, monkeypatch, paid_entitlement, lang
):
    _, token = paid_entitlement
    create = Mock(side_effect=lambda event_type, marker: share_resource(marker))
    monkeypatch.setattr(shares, "create_share", create)
    path = f"/consultation/book/{token}?lang={lang}"
    page = client.get(path)
    assert page.status_code == 200
    invalid = client.post(path)
    assert invalid.status_code == 403
    assert ("Reopen" if lang == "en" else "Откройте ссылку") in invalid.text
    create.assert_not_called()
    assert share_incidents(db_session) == []
    form = dict(re.findall(r'name="(csrf_\w+)" value="([0-9a-f]+)"', page.text))
    reply = client.post(path, data=form, follow_redirects=False)
    assert reply.status_code == 303
    assert reply.headers["cache-control"] == "private, no-store, max-age=0"
    assert reply.headers["referrer-policy"] == "no-referrer"
    assert reply.headers["location"].startswith("https://calendly.com/d/")
    assert token not in reply.headers["location"]


@pytest.mark.parametrize("incident_write_fails", [False, True])
def test_provider_failure_returns_sanitized_error(
    client, db_session, monkeypatch, paid_entitlement, caplog, incident_write_fails
):
    _, token = paid_entitlement
    error = api.CalendlyAPIError("sensitive provider diagnostic")
    monkeypatch.setattr(shares, "create_share", Mock(side_effect=error))
    monkeypatch.setattr(shares, "find_share", Mock(side_effect=error))
    if incident_write_fails:
        monkeypatch.setattr(
            shares,
            "lock_incident_writes",
            Mock(side_effect=SQLAlchemyError("private database details")),
        )
    path = f"/consultation/book/{token}?lang=en"
    page = client.get(path)
    form = dict(re.findall(r'name="(csrf_\w+)" value="([0-9a-f]+)"', page.text))
    response = client.post(path, data=form)
    assert response.status_code == 503
    assert response.headers["referrer-policy"] == "no-referrer"
    assert response.headers["cache-control"].startswith("private, no-store")
    assert "temporarily unavailable" in response.text
    assert all(
        value not in response.text
        for value in (
            token,
            str(error),
            settings.SECRET_KEY,
            settings.CALENDLY_PERSONAL_ACCESS_TOKEN,
        )
    )
    assert len(share_incidents(db_session)) == (0 if incident_write_fails else 1)
    diagnostics = "\n".join(
        record.getMessage()
        for record in caplog.records
        if record.name == shares.__name__
    )
    assert (
        "Calendly Share incident recording failed" in diagnostics
    ) == incident_write_fails
    assert all(
        value not in diagnostics
        for value in (token, str(error), "private database details")
    )

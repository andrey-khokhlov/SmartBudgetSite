import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, timedelta
from threading import Barrier

import httpx
import pytest
from sqlalchemy import inspect, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.dependencies import get_db
from app.models.consultation_cancellation import ConsultationCancellation
from app.models.consultation_cancellation_notification import (
    ConsultationCancellationNotification as Notification,
)
from app.models.consultation_entitlement import ConsultationEntitlementStatus
from app.models.enums import PaymentStatus
from app.models.refund_request import RefundRequest
from app.services import consultation_cancellation_alert_service as dispatcher
from app.services.calendly.calendly_api_client import CALENDLY_API_BASE_URL as ROOT
from app.services.calendly.share_service import signed_correlation
from app.services.webhooks import calendly_cancellation_service as cancellation
from app.services.webhooks.calendly_webhook_service import process_calendly_webhook
from tests.api.test_calendly_webhook_route import _build_calendly_signature_header
from tests.services.test_consultation_entitlement_service import (
    create_test_consultation_entitlement,
)
from tests.test_purchase_email_failure_classification_postgres import (  # noqa: F401
    disposable_postgres,
)

EVENT = ROOT + "/scheduled_events/BOOKED"
INVITEE = EVENT + "/invitees/CUSTOMER"
EVENT_TYPE = ROOT + "/event_types/SMARTBUDGET"
SECRET = "cancellation-webhook-test"
CALENDAR = "https://calendar.google.com/calendar/u/0/r"


def _owner(db, *, linked=True):
    owner = create_test_consultation_entitlement(db)
    owner.calendly_event_type_uri = EVENT_TYPE
    owner.calendly_share_uri = ROOT + "/shares/BOOKING"
    owner.provisioning_reference = "A" * 22
    if linked:
        owner.status = ConsultationEntitlementStatus.BOOKED
        owner.booking_provider = "calendly"
        owner.provider_event_uri = EVENT
        owner.provider_invitee_uri = INVITEE
        owner.booked_at = owner.created_at
    db.commit()
    return owner


@pytest.fixture
def booking(monkeypatch):
    invitee = {
        "uri": INVITEE,
        "event": EVENT,
        "status": "canceled",
        "rescheduled": False,
        "name": "Jordan <Client>",
        "email": "jordan@example.com",
        "timezone": "America/New_York",
        "cancellation": {"reason": "Schedule conflict"},
    }
    scheduled = {
        "uri": EVENT,
        "status": "canceled",
        "event_type": EVENT_TYPE,
        "start_time": "2026-12-14T16:30:00Z",
    }
    resources = {
        resource["uri"].removeprefix(ROOT): resource
        for resource in (invitee, scheduled)
    }
    monkeypatch.setattr(cancellation, "get_resource", resources.__getitem__)
    monkeypatch.setattr(settings, "SECRET_KEY", "test-share-signing-key")
    monkeypatch.setattr(settings, "ADMIN_NOTIFICATION_EMAIL", "admin@example.com")
    monkeypatch.setattr(settings, "CALENDLY_WEBHOOK_SIGNING_SECRET", SECRET)
    return {"event": "invitee.canceled", "payload": dict(invitee)}, resources


def _post(client, payload):
    body = json.dumps(payload).encode()
    signature = _build_calendly_signature_header(body, SECRET, str(int(time.time())))
    return client.post(
        "/v1/webhooks/calendly",
        content=body,
        headers={
            "Content-Type": "application/json",
            "Calendly-Webhook-Signature": signature,
        },
    )


def test_webhook_commits_one_notification_and_preserves_business_state(
    client, db_session, booking, monkeypatch
):
    owner = _owner(db_session)
    owner_id, booked_at = owner.id, owner.booked_at
    payload, resources = booking
    assert _post(client, payload).status_code == 204
    monkeypatch.setattr(settings, "ADMIN_NOTIFICATION_EMAIL", "new@example.com")
    resources[INVITEE.removeprefix(ROOT)]["cancellation"] = {"reason": "Changed"}
    assert _post(client, payload).status_code == 204
    resources.clear()
    monkeypatch.setattr(settings, "ADMIN_NOTIFICATION_EMAIL", "")
    assert _post(client, payload).status_code == 204

    with Session(db_session.get_bind()) as fresh:
        row = fresh.scalars(select(Notification)).one()
        assert row.provider_invitee_uri == INVITEE
        assert row.consultant_reference == "founder"
        assert row.recipient_type == row.recipient_reference == "administrator"
        assert row.recipient_email == "admin@example.com"
        assert row.status == "pending" and row.attempt_count == 0
        assert f"Consultation #{owner_id}" in row.text_body
        assert "Schedule conflict" in row.text_body and "Changed" not in row.text_body
        persisted = fresh.get(type(owner), owner_id)
        assert persisted.status == ConsultationEntitlementStatus.BOOKED
        assert (
            persisted.booked_at == booked_at
            and persisted.provider_invitee_uri == INVITEE
        )
        assert persisted.sale_item.sale.payment_status == PaymentStatus.PAID
        assert fresh.scalars(select(ConsultationCancellation)).all() == []
        assert fresh.scalars(select(RefundRequest)).all() == []


@pytest.mark.parametrize(
    "case",
    [
        "unknown",
        "wrong_type",
        "wrong_invitee",
        "webhook_reschedule",
        "provider_reschedule",
        "provider_successor",
    ],
)
def test_unrelated_or_rescheduled_cancellation_does_not_queue(
    client, db_session, booking, case
):
    if case != "unknown":
        _owner(db_session)
    payload, resources = booking
    invitee = resources[INVITEE.removeprefix(ROOT)]
    if case == "wrong_type":
        resources[EVENT.removeprefix(ROOT)]["event_type"] = ROOT + "/event_types/OTHER"
    elif case == "wrong_invitee":
        invitee["uri"] = EVENT + "/invitees/OTHER"
    elif case == "webhook_reschedule":
        payload["payload"]["rescheduled"] = True
    elif case == "provider_reschedule":
        invitee["rescheduled"] = True
    elif case == "provider_successor":
        successor = ROOT + "/scheduled_events/REPLACEMENT/invitees/NEW"
        invitee["new_invitee"] = successor
        resources[successor.removeprefix(ROOT)] = {
            "uri": successor,
            "old_invitee": INVITEE,
            "status": "active",
        }
    assert _post(client, payload).status_code == 204
    assert db_session.scalars(select(Notification)).all() == []


@pytest.mark.parametrize("linked_predecessor", [False, True])
def test_out_of_order_final_cancellation_is_owned_without_booking_mutation(
    client,
    db_session,
    booking,
    linked_predecessor,
):
    owner = _owner(db_session, linked=linked_predecessor)
    payload, resources = booking
    invitee = resources[INVITEE.removeprefix(ROOT)]
    if linked_predecessor:
        predecessor_event = ROOT + "/scheduled_events/PREVIOUS"
        predecessor = predecessor_event + "/invitees/CUSTOMER"
        owner.provider_event_uri, owner.provider_invitee_uri = (
            predecessor_event,
            predecessor,
        )
        db_session.commit()
        invitee["old_invitee"] = predecessor
        resources[predecessor.removeprefix(ROOT)] = {
            "uri": predecessor,
            "event": predecessor_event,
            "status": "canceled",
            "rescheduled": True,
            "new_invitee": INVITEE,
        }
    else:
        invitee["created_at"] = owner.created_at.replace(tzinfo=UTC).isoformat()
        invitee["tracking"] = {
            "utm_content": signed_correlation(
                owner.calendly_share_uri, owner.provisioning_reference
            )
        }
    expected = owner.provider_invitee_uri, owner.status
    assert _post(client, payload).status_code == 204
    assert (
        db_session.scalars(select(Notification)).one().provider_invitee_uri == INVITEE
    )
    db_session.refresh(owner)
    assert (owner.provider_invitee_uri, owner.status) == expected


def test_copied_tracking_cannot_override_the_linked_invitee(
    client, db_session, booking
):
    linked = _owner(db_session)
    linked.provider_invitee_uri = EVENT + "/invitees/DIFFERENT"
    linked.provisioning_reference = "B" * 22
    linked.calendly_share_uri = ROOT + "/shares/LINKED"
    linked.sale_item.service_addon.package_code = "LINKED"
    db_session.commit()
    unlinked = _owner(db_session, linked=False)
    payload, resources = booking
    invitee = resources[INVITEE.removeprefix(ROOT)]
    invitee["created_at"] = unlinked.created_at.replace(tzinfo=UTC).isoformat()
    invitee["tracking"] = {
        "utm_content": signed_correlation(
            unlinked.calendly_share_uri, unlinked.provisioning_reference
        )
    }
    assert _post(client, payload).status_code == 204
    assert db_session.scalars(select(Notification)).all() == []


def test_transaction_rolls_back_and_commit_failure_is_retryable(
    client, db_session, booking, monkeypatch
):
    _owner(db_session)
    payload, _ = booking
    process_calendly_webhook(db_session, payload)
    assert db_session.scalars(select(Notification)).one().status == "pending"
    with Session(db_session.get_bind()) as fresh:
        assert fresh.scalars(select(Notification)).all() == []
    db_session.rollback()

    def fail_commit(self):
        raise SQLAlchemyError("private database details")

    with monkeypatch.context() as patch:
        patch.setattr(Session, "commit", fail_commit)
        response = _post(client, payload)
    assert response.status_code == 503
    assert response.json() == {"detail": "Calendly processing temporarily unavailable"}
    assert db_session.scalars(select(Notification)).all() == []
    assert _post(client, payload).status_code == 204


@pytest.mark.parametrize(
    "problem", ["missing_recipient", "invalid_recipient", "provider_still_active"]
)
def test_unavailable_configuration_or_unconfirmed_cancellation_returns_retryable_response(
    client,
    db_session,
    booking,
    monkeypatch,
    problem,
):
    _owner(db_session)
    payload, resources = booking
    if problem == "missing_recipient":
        monkeypatch.setattr(settings, "ADMIN_NOTIFICATION_EMAIL", "")
    elif problem == "invalid_recipient":
        monkeypatch.setattr(settings, "ADMIN_NOTIFICATION_EMAIL", "invalid")
    else:
        resources[EVENT.removeprefix(ROOT)]["status"] = "active"
    assert _post(client, payload).status_code == 503
    assert db_session.scalars(select(Notification)).all() == []


@pytest.fixture
def queued(db_session, booking, monkeypatch):
    _owner(db_session)
    payload, resources = booking
    resources[INVITEE.removeprefix(ROOT)]["cancellation"] = {
        "reason": "Away https://calendly.com/cancellations/private https://calendar.google.com/calendar/u/0/r/search?q=x https://example.com/admin/sale/1"
    }
    process_calendly_webhook(db_session, payload)
    db_session.commit()
    row = db_session.scalars(select(Notification)).one()
    due = row.next_attempt_at.replace(tzinfo=UTC)
    db_session.rollback()
    monkeypatch.setattr(settings, "RESEND_API_KEY", "test-key")
    monkeypatch.setattr(settings, "MAIL_FROM_EMAIL", "sender@example.com")
    monkeypatch.setattr(settings, "MAIL_FROM_NAME", "Sender")
    monkeypatch.setattr(
        settings, "CONSULTATION_CANCELLATION_ALERT_DELIVERY_ENABLED", True
    )
    return due


def test_resend_retry_reuses_key_and_exact_message_and_contains_only_approved_link(
    db_session, queued, monkeypatch
):
    requests = []
    accepted = {}

    def post(url, *, headers, json, timeout):
        assert not db_session.in_transaction()
        key = headers["Idempotency-Key"]
        requests.append((key, json))
        if key not in accepted:
            accepted[key] = "resend-id"
            raise httpx.ReadTimeout("Response lost after acceptance")
        return httpx.Response(200, json={"id": accepted[key]})

    monkeypatch.setattr(httpx, "post", post)
    assert dispatcher.dispatch_consultation_cancellation_alerts(
        db_session, clock=lambda: queued
    )["by_result"] == {"pending": 1}
    monkeypatch.setattr(settings, "MAIL_FROM_EMAIL", "changed@example.com")
    retry = queued + timedelta(minutes=1)
    assert dispatcher.dispatch_consultation_cancellation_alerts(
        db_session, clock=lambda: retry
    )["by_result"] == {"delivered": 1}
    assert (
        dispatcher.dispatch_consultation_cancellation_alerts(
            db_session, clock=lambda: retry
        )["attempted"]
        == 0
    )
    assert len(requests) == 2 and requests[0] == requests[1] and len(accepted) == 1
    key, body = requests[0]
    assert key.startswith("consultation-cancellation/")
    assert body["from"] == "Sender <sender@example.com>"
    assert body["to"] == ["admin@example.com"]
    assert "Jordan <Client>" in body["text"] and "Jordan &lt;Client&gt;" in body["html"]
    for version in (body["text"], body["html"]):
        for value in (
            "jordan@example.com",
            "2026-12-14 11:30",
            "2026-12-14 16:30 UTC",
            "America/New_York",
            "Booking reference",
            "Canceled in Calendly",
            "Away",
            CALENDAR,
        ):
            assert value in version
        assert version.count("https://") == 1
        for prohibited in (INVITEE, EVENT, "/search?", "GOOGLE_CALENDAR_ID", "/admin/"):
            assert prohibited not in version
    assert (
        db_session.scalars(select(Notification)).one().provider_message_id
        == "resend-id"
    )


@pytest.mark.parametrize("interrupted_claim", [False, True])
def test_dispatch_stops_ambiguous_retry_at_safety_boundary(
    db_session, queued, monkeypatch, interrupted_claim
):
    calls = []

    def post(*args, **kwargs):
        calls.append(True)
        raise httpx.ReadTimeout("No response")

    monkeypatch.setattr(httpx, "post", post)
    if interrupted_claim:
        notification_id = db_session.scalar(select(Notification.id))
        db_session.rollback()
        assert isinstance(
            dispatcher._claim(db_session, notification_id, clock=lambda: queued),
            dispatcher.Claim,
        )
    else:
        dispatcher.dispatch_consultation_cancellation_alerts(
            db_session, clock=lambda: queued
        )
    boundary = queued + timedelta(hours=23)
    summary = dispatcher.dispatch_consultation_cancellation_alerts(
        db_session, clock=lambda: boundary
    )
    assert summary["attempted"] == 0
    assert summary["by_result"] == {"reconciliation_required": 1}
    assert len(calls) == (0 if interrupted_claim else 1)
    row = db_session.scalars(select(Notification)).one()
    assert row.attempt_count == 1 and row.last_error == "idempotency_window_elapsed"
    assert row.ambiguous_since.replace(tzinfo=UTC) == queued


@pytest.mark.parametrize("result", ["conflict", "temporary"])
def test_dispatch_handles_conflict_or_definitive_transient_response(
    db_session,
    queued,
    monkeypatch,
    result,
):
    code = 409 if result == "conflict" else 429
    error = (
        "invalid_idempotent_request" if result == "conflict" else "rate_limit_exceeded"
    )
    monkeypatch.setattr(
        httpx, "post", lambda *a, **k: httpx.Response(code, json={"name": error})
    )
    summary = dispatcher.dispatch_consultation_cancellation_alerts(
        db_session, clock=lambda: queued
    )
    row = db_session.scalars(select(Notification)).one()
    if result == "conflict":
        assert summary["by_result"] == {"reconciliation_required": 1}
        assert row.last_error == "idempotency_conflict"
    else:
        assert summary["by_result"] == {"pending": 1}
        assert row.ambiguous_since is None
        assert row.next_attempt_at.replace(tzinfo=UTC) == queued + timedelta(minutes=1)


def test_delivery_flag_and_dry_run_leave_the_queued_row_intact(
    db_session, queued, monkeypatch
):
    monkeypatch.setattr(
        settings, "CONSULTATION_CANCELLATION_ALERT_DELIVERY_ENABLED", False
    )
    assert (
        dispatcher.dispatch_consultation_cancellation_alerts(
            db_session, clock=lambda: queued
        )["status"]
        == "disabled"
    )
    preview = dispatcher.dispatch_consultation_cancellation_alerts(
        db_session, dry_run=True, clock=lambda: queued
    )
    assert preview["selected_notifications"] == 1 and preview["attempted"] == 0
    row = db_session.scalars(select(Notification)).one()
    assert row.status == "pending" and row.attempt_count == 0


def test_migration_and_concurrent_webhooks(
    disposable_postgres, booking, monkeypatch  # noqa: F811
):
    engine, env = disposable_postgres

    def alembic(*args):
        return subprocess.run(
            [sys.executable, "-m", "alembic", *args],
            env=env,
            capture_output=True,
            text=True,
            timeout=45,
        )

    for args in (
        ("upgrade", "57bd2a6e804f"),
        ("downgrade", "1f52ddcbfa73"),
        ("upgrade", "57bd2a6e804f"),
    ):
        result = alembic(*args)
        assert result.returncode == 0, result.stderr

    columns = {
        column["name"]
        for column in inspect(engine).get_columns(Notification.__tablename__)
    }
    assert columns == {column.name for column in Notification.__table__.columns}
    with Session(engine) as db:
        _owner(db)

    barrier = Barrier(2, timeout=10)
    payload, _ = booking
    enqueue = cancellation.enqueue_cancellation_notification

    def competing_insert(*args, **kwargs):
        barrier.wait()
        return enqueue(*args, **kwargs)

    monkeypatch.setattr(
        cancellation, "enqueue_cancellation_notification", competing_insert
    )

    def deliver():
        with Session(engine) as db:
            process_calendly_webhook(db, payload)
            db.commit()

    with ThreadPoolExecutor(max_workers=2) as workers:
        jobs = [workers.submit(deliver) for _ in range(2)]
        for job in jobs:
            job.result(timeout=15)
    with Session(engine) as db:
        assert db.scalars(select(Notification)).one().provider_invitee_uri == INVITEE
    result = alembic("downgrade", "1f52ddcbfa73")
    assert result.returncode != 0 and "notification history exists" in result.stderr


@pytest.fixture
def postgres_webhook(client, disposable_postgres, monkeypatch):  # noqa: F811
    engine, env = disposable_postgres
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "57bd2a6e804f"],
        env=env,
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert result.returncode == 0, result.stderr

    def get_test_db():
        with Session(engine) as db:
            yield db

    monkeypatch.setitem(client.app.dependency_overrides, get_db, get_test_db)
    return client, engine


def _predecessor_chain(resources, length=2):
    successor = resources[INVITEE.removeprefix(ROOT)]
    predecessors = []
    for step in range(length):
        event_uri = ROOT + f"/scheduled_events/PREVIOUS-{step}"
        predecessor = {
            "uri": event_uri + "/invitees/CUSTOMER",
            "event": event_uri,
            "status": "canceled",
            "rescheduled": True,
            "new_invitee": successor["uri"],
        }
        resources[predecessor["uri"].removeprefix(ROOT)] = predecessor
        resources[event_uri.removeprefix(ROOT)] = {
            "uri": event_uri,
            "event_type": EVENT_TYPE,
            "status": "canceled",
        }
        successor["old_invitee"] = predecessor["uri"]
        predecessors.append(predecessor)
        successor = predecessor
    return predecessors


def _anchor_predecessor_chain(db, original, *, linked):
    owner = _owner(db, linked=linked)
    if linked:
        owner.provider_event_uri = original["event"]
        owner.provider_invitee_uri = original["uri"]
        db.commit()
    else:
        original["created_at"] = owner.created_at.isoformat()
        original["tracking"] = {
            "utm_content": signed_correlation(
                owner.calendly_share_uri, owner.provisioning_reference
            )
        }
    return owner


@pytest.mark.parametrize(
    "linked", [True, False], ids=["linked-original", "signed-share"]
)
def test_postgres_final_cancellation_after_multiple_reschedules(
    postgres_webhook, booking, linked
):
    client, engine = postgres_webhook
    payload, resources = booking
    intermediate, original = _predecessor_chain(resources)
    with Session(engine) as db:
        owner = _anchor_predecessor_chain(db, original, linked=linked)
        owner_id = owner.id
        before = (
            owner.status,
            owner.provider_event_uri,
            owner.provider_invitee_uri,
            owner.booked_at,
        )
        intermediate["created_at"] = (
            owner.expires_at + timedelta(seconds=1)
        ).isoformat()

    for predecessor in (original, intermediate):
        # Calendly's authoritative link still suppresses an incomplete webhook.
        incomplete = dict(predecessor, rescheduled=False, new_invitee=None)
        assert (
            _post(
                client, {"event": "invitee.canceled", "payload": incomplete}
            ).status_code
            == 204
        )
    with Session(engine) as db:
        assert db.scalars(select(Notification)).all() == []

    assert _post(client, payload).status_code == 204
    assert _post(client, payload).status_code == 204
    with Session(engine) as db:
        row = db.scalars(select(Notification)).one()
        assert row.provider_invitee_uri == INVITEE
        owner = db.get(type(owner), owner_id)
        assert (
            owner.status,
            owner.provider_event_uri,
            owner.provider_invitee_uri,
            owner.booked_at,
        ) == before
        assert owner.sale_item.sale.payment_status == PaymentStatus.PAID
        assert db.scalars(select(ConsultationCancellation)).all() == []
        assert db.scalars(select(RefundRequest)).all() == []


@pytest.mark.parametrize(
    "invalid", ["cycle", "backlink", "event-type", "tracking", "window", "hop-limit"]
)
def test_postgres_invalid_predecessor_chains_do_not_queue(
    postgres_webhook, booking, monkeypatch, invalid
):
    client, engine = postgres_webhook
    payload, resources = booking
    length = cancellation.MAX_PREDECESSOR_HOPS + 1 if invalid == "hop-limit" else 2
    predecessors = _predecessor_chain(resources, length)
    intermediate, original = predecessors[0], predecessors[-1]
    with Session(engine) as db:
        owner = _anchor_predecessor_chain(db, original, linked=invalid == "cycle")
        if invalid == "window":
            original["created_at"] = (
                owner.expires_at + timedelta(seconds=1)
            ).isoformat()

    if invalid == "cycle":
        original["old_invitee"] = intermediate["uri"]
    elif invalid == "backlink":
        original["new_invitee"] = INVITEE
    elif invalid == "event-type":
        resources[intermediate["event"].removeprefix(ROOT)]["event_type"] = (
            ROOT + "/event_types/OTHER"
        )
    elif invalid == "tracking":
        intermediate["tracking"] = {"utm_content": "invalid-share-correlation"}

    requests = []

    def get_resource(path):
        requests.append(path)
        return resources[path]

    monkeypatch.setattr(cancellation, "get_resource", get_resource)
    assert _post(client, payload).status_code == 204
    with Session(engine) as db:
        assert db.scalars(select(Notification)).all() == []
    if invalid == "cycle":
        assert requests.count(intermediate["uri"].removeprefix(ROOT)) == 1
    if invalid == "hop-limit":
        assert predecessors[-2]["uri"].removeprefix(ROOT) in requests
        assert original["uri"].removeprefix(ROOT) not in requests

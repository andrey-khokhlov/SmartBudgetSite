from contextlib import nullcontext
from datetime import UTC, datetime, timedelta
from io import BytesIO
from unittest.mock import Mock, call

import pytest
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.models.feedback import FeedbackMessage
from app.models.feedback_attachment import FeedbackAttachment
from app.models.feedback_notification import FeedbackNotification
from app.models.product import Product
from app.repositories.feedback_notification_repository import (
    enqueue_feedback_notifications,
)
from app.services import feedback_service
from app.services import purchase_alert_dispatcher_service as dispatcher
from app.services.feedback_attachment_service import feedback_storage_root

ISSUE = "download_issue"


def submit(db_session, message_type=ISSUE, *, attachments=None):
    feedback = feedback_service.submit_feedback(
        db_session,
        message_type=message_type,
        email="private@example.com",
        subject="Private subject and payment reference",
        message="Private text with a download token and URL",
        name="Private name",
        page_url="https://example.com/download/private-token",
        user_agent=None,
        support_reference="DL-ABCDEFGH" if message_type == ISSUE else None,
        purchase_reference=None,
        attachments=attachments or [],
    )
    feedback_id = feedback.id
    db_session.rollback()  # End the read transaction from the service's refresh.
    return feedback_id


def attachment():
    return feedback_service.FeedbackAttachmentInput(
        filename="private.pdf",
        content_type="application/pdf",
        file=BytesIO(b"%PDF private attachment"),
    )


def notifications(db_session, feedback_id):
    return {
        row.channel: row
        for row in db_session.scalars(
            select(FeedbackNotification).where(
                FeedbackNotification.feedback_id == feedback_id
            )
        )
    }


@pytest.fixture
def senders(db_session, monkeypatch):
    monkeypatch.setattr(settings, "PURCHASE_ALERT_DELIVERY_ENABLED", True)

    def accepted(*args, **kwargs):
        assert not db_session.in_transaction()
        return None

    transports = Mock()
    transports.telegram.side_effect = accepted
    transports.smtp.side_effect = accepted
    monkeypatch.setattr(dispatcher, "send_telegram_alert", transports.telegram)
    monkeypatch.setattr(dispatcher, "send_smtp_alert", transports.smtp)
    return transports


@pytest.mark.parametrize(
    "message_type", ["purchase_issue", "download_issue", "purchase_support"]
)
def test_submission_enqueues_both_channels_without_sending(
    db_session, senders, message_type
):
    feedback_id = submit(db_session, message_type, attachments=[attachment()])
    assert db_session.get(FeedbackMessage, feedback_id).type == message_type
    entries = notifications(db_session, feedback_id)
    assert set(entries) == {"telegram", "smtp"}
    assert all(
        row.status == "pending" and row.attempt_count == 0 for row in entries.values()
    )
    assert (
        db_session.get(FeedbackMessage, feedback_id).attachments[0].original_filename
        == "private.pdf"
    )
    assert senders.mock_calls == []


@pytest.mark.parametrize(
    "message_type", ["site_issue", "general_question", "product_feedback"]
)
def test_ordinary_feedback_does_not_enqueue(db_session, monkeypatch, message_type):
    if message_type == "product_feedback":
        product = Product(
            family_slug="test-product",
            slug="test-product",
            name="Test product",
            archive_path="product.zip",
            edition="Standard",
            status="in_sale",
        )
        db_session.add(product)
        db_session.flush()
        monkeypatch.setattr(
            feedback_service,
            "resolve_verified_product_id",
            Mock(return_value=product.id),
        )
        db_session.commit()
    feedback_id = submit(db_session, message_type)
    assert db_session.get(FeedbackMessage, feedback_id).type == message_type
    assert (
        db_session.scalar(select(func.count()).select_from(FeedbackNotification)) == 0
    )


def test_outbox_persistence_failure_rolls_back_feedback_and_attachment(
    db_session, monkeypatch
):
    def fail_after_insert(db, *, feedback_id, now):
        enqueue_feedback_notifications(db, feedback_id=feedback_id, now=now)
        raise SQLAlchemyError("outbox persistence failed")

    monkeypatch.setattr(
        feedback_service, "enqueue_feedback_notifications", fail_after_insert
    )
    with pytest.raises(HTTPException) as error:
        submit(db_session, attachments=[attachment()])

    assert error.value.status_code == 500
    for model in (FeedbackMessage, FeedbackAttachment, FeedbackNotification):
        assert db_session.scalar(select(func.count()).select_from(model)) == 0
    assert list(feedback_storage_root().iterdir()) == []


def test_telegram_acceptance_suppresses_smtp_and_repeated_enqueue_keeps_state(
    db_session, senders
):
    feedback_id = submit(db_session)
    dispatcher.dispatch_feedback_alerts(db_session)
    enqueue_feedback_notifications(
        db_session, feedback_id=feedback_id, now=datetime.now(UTC)
    )
    db_session.commit()
    assert dispatcher.dispatch_feedback_alerts(db_session)["attempted"] == 0

    entries = notifications(db_session, feedback_id)
    assert len(entries) == 2
    assert entries["telegram"].status == "delivered"
    assert entries["telegram"].delivered_at is not None
    assert entries["telegram"].attempt_count == 1
    assert entries["smtp"].status == "skipped"
    assert entries["smtp"].skip_reason == "other_channel_succeeded"
    assert entries["smtp"].attempt_count == 0
    assert [entry[0] for entry in senders.mock_calls] == ["telegram"]


def test_unconfirmed_telegram_falls_back_to_smtp_with_only_safe_metadata(
    db_session, senders
):
    feedback_id = submit(db_session, attachments=[attachment()])
    senders.telegram.side_effect = None
    senders.telegram.return_value = "ambiguous"
    result = dispatcher.dispatch_feedback_alerts(db_session)

    payload = f"SmartBudget Feedback #{feedback_id} · Purchase and download support\nReview Feedback in Admin."
    assert senders.mock_calls == [
        call.telegram(payload),
        call.smtp(payload, subject="SmartBudget feedback alert"),
    ]
    assert result["by_result"] == {"pending": 1, "delivered": 1}
    entries = notifications(db_session, feedback_id)
    assert entries["telegram"].status == "skipped"
    assert entries["telegram"].last_error == "ambiguous"
    assert entries["smtp"].status == "delivered"


def test_delivery_failure_keeps_feedback_and_retries_only_the_due_channel(
    db_session, senders
):
    feedback_id = submit(db_session, attachments=[attachment()])
    now = datetime.now(UTC)
    senders.telegram.side_effect = None
    senders.telegram.return_value = "temporary"
    senders.smtp.side_effect = None
    senders.smtp.return_value = "permanent"

    assert dispatcher.dispatch_feedback_alerts(db_session, clock=lambda: now)[
        "by_result"
    ] == {
        "pending": 1,
        "failed": 1,
    }
    entries = notifications(db_session, feedback_id)
    assert entries["telegram"].last_error == "temporary"
    assert entries["telegram"].next_attempt_at.replace(tzinfo=UTC) == now + timedelta(
        minutes=1
    )
    assert entries["smtp"].last_error == "permanent"
    assert (
        db_session.get(FeedbackMessage, feedback_id).attachments[0].original_filename
        == "private.pdf"
    )
    assert len(list(feedback_storage_root().iterdir())) == 1
    db_session.rollback()

    assert (
        dispatcher.dispatch_feedback_alerts(db_session, clock=lambda: now)["attempted"]
        == 0
    )
    later = now + timedelta(minutes=1)
    senders.telegram.return_value = None
    assert dispatcher.dispatch_feedback_alerts(db_session, clock=lambda: later)[
        "by_result"
    ] == {"delivered": 1}
    assert senders.smtp.call_count == 1
    assert notifications(db_session, feedback_id)["telegram"].attempt_count == 2


def test_feedback_lease_blocks_both_channels_and_fences_old_completion(
    db_session, senders
):
    feedback_id = submit(db_session)
    now = datetime.now(UTC)
    abandoned = dispatcher._claim(
        db_session,
        feedback_id,
        clock=lambda: now,
        attempted=set(),
        lock_target=dispatcher._lock_feedback_alert,
    )
    assert abandoned.channel == "telegram"
    assert (
        dispatcher.dispatch_feedback_alerts(db_session, clock=lambda: now)["attempted"]
        == 0
    )
    assert senders.mock_calls == []

    later = now + dispatcher.SEND_LEASE
    assert (
        dispatcher.dispatch_feedback_alerts(db_session, clock=lambda: later)[
            "attempted"
        ]
        == 1
    )
    assert (
        dispatcher._finish(
            db_session,
            feedback_id,
            abandoned,
            "temporary",
            clock=lambda: later,
            lock_target=dispatcher._lock_feedback_alert,
        )
        == "stale_claim"
    )
    assert notifications(db_session, feedback_id)["telegram"].attempt_count == 2


def test_feedback_dispatch_is_bounded_and_dry_run_is_read_only(
    db_session, senders, monkeypatch
):
    feedback_ids = [submit(db_session) for _ in range(dispatcher.MAX_FEEDBACK + 1)]
    monkeypatch.setattr(settings, "PURCHASE_ALERT_DELIVERY_ENABLED", False)
    assert dispatcher.dispatch_feedback_alerts(db_session)["status"] == "disabled"
    dry_run = dispatcher.dispatch_feedback_alerts(db_session, dry_run=True)
    assert dry_run["selected_feedback"] == dispatcher.MAX_FEEDBACK
    assert dry_run["attempted"] == 0
    assert senders.mock_calls == []

    monkeypatch.setattr(settings, "PURCHASE_ALERT_DELIVERY_ENABLED", True)
    assert (
        dispatcher.dispatch_feedback_alerts(db_session)["attempted"]
        == dispatcher.MAX_FEEDBACK
    )
    assert notifications(db_session, feedback_ids[-1])["telegram"].attempt_count == 0


def test_postgresql_advisory_lock_skips_overlapping_feedback_pass(monkeypatch):
    monkeypatch.setattr(settings, "PURCHASE_ALERT_DELIVERY_ENABLED", True)
    db = Mock()
    engine = db.get_bind.return_value
    engine.dialect.name = "postgresql"
    lock = Mock(return_value=nullcontext(False))
    monkeypatch.setattr(dispatcher, "lock_recovery_pass", lock)

    assert dispatcher.dispatch_feedback_alerts(db) == {
        "status": "already_running",
        "attempted": 0,
    }
    lock.assert_called_once_with(engine, lock_id=dispatcher.FEEDBACK_DISPATCH_LOCK_ID)
    db.begin.assert_not_called()

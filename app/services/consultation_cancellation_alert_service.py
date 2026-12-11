from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from html import escape

from sqlalchemy.orm import Session

from app.core.config import settings
from app.repositories.consultation_cancellation_notification_repository import (
    lock_notification,
    read_dispatch_candidates,
)
from app.services.email_transport import (
    EmailTransportAmbiguousError,
    EmailTransportDefinitiveError,
    EmailTransportIdempotencyConflictError,
    EmailTransportTransientError,
    TransactionalEmail,
)
from app.services.purchase_alert_dispatcher_service import (
    RETRY_MINUTES,
    SEND_LEASE,
    _dispatch_with_lock,
    _utc,
)
from app.services.purchase_email_delivery_service import AMBIGUOUS_RETRY_WINDOW
from app.services.resend_email_transport import ResendEmailTransport

DISPATCH_LOCK_ID = 812194340111
MAX_NOTIFICATIONS = 20
GOOGLE_CALENDAR_URL = "https://calendar.google.com/calendar/u/0/r"


@dataclass(frozen=True)
class Claim:
    attempt: int
    ambiguous_since: datetime
    previously_ambiguous: bool
    message: TransactionalEmail


def dispatch_consultation_cancellation_alerts(
    db: Session,
    *,
    dry_run: bool = False,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> dict:
    return _dispatch_with_lock(
        db,
        DISPATCH_LOCK_ID,
        _dispatch_pass,
        dry_run=dry_run,
        clock=clock,
        enabled=settings.CONSULTATION_CANCELLATION_ALERT_DELIVERY_ENABLED,
    )


def _claim(db: Session, notification_id: int, *, clock) -> Claim | str:
    with db.begin():
        row = lock_notification(db, notification_id)
        now = clock()
        if row is None or row.status not in {"pending", "sending"}:
            return "stale_claim"
        if row.status == "sending" and _utc(row.next_attempt_at) > now:
            return "stale_claim"
        original = (
            _utc(row.ambiguous_since) if row.ambiguous_since is not None else None
        )
        if original is not None and now >= original + AMBIGUOUS_RETRY_WINDOW:
            row.status = "reconciliation_required"
            row.last_error = "idempotency_window_elapsed"
            return row.status
        if _utc(row.next_attempt_at) > now:
            return "stale_claim"

        if row.sender_email is None:
            row.sender_email = settings.MAIL_FROM_EMAIL.strip()
            row.sender_name = settings.MAIL_FROM_NAME.strip()
        # If the process stops after the claim commits, assume Resend may have accepted it.
        row.ambiguous_since = original or now
        row.status = "sending"
        row.attempt_count += 1
        row.next_attempt_at = now + SEND_LEASE
        html_details = escape(row.text_body).replace("\n", "<br>")
        message = TransactionalEmail(
            recipient=row.recipient_email,
            sender_email=row.sender_email,
            sender_name=row.sender_name or "SmartBudget",
            subject="SmartBudget consultation canceled in Calendly",
            text_body=f"{row.text_body}\n\nGoogle Calendar: {GOOGLE_CALENDAR_URL}",
            html_body=(
                f"<p>{html_details}</p>"
                f'<p><a href="{GOOGLE_CALENDAR_URL}">Open Google Calendar</a></p>'
            ),
            idempotency_key=f"consultation-cancellation/{row.id}",
        )
        return Claim(
            row.attempt_count, row.ambiguous_since, original is not None, message
        )


def _finish(
    db: Session,
    notification_id: int,
    claim: Claim,
    *,
    outcome: str,
    provider_message_id: str | None = None,
    clock,
) -> str:
    with db.begin():
        row = lock_notification(db, notification_id)
        if row is None or row.status != "sending" or row.attempt_count != claim.attempt:
            return "stale_claim"
        now = clock()
        if outcome == "accepted":
            row.status = "delivered"
            row.delivered_at = now
            row.provider_message_id = provider_message_id
            row.ambiguous_since = None
            row.last_error = None
            return row.status

        row.last_error = outcome
        if outcome in {"idempotency_conflict", "idempotency_window_elapsed"} or (
            outcome == "permanent" and claim.previously_ambiguous
        ):
            row.status = "reconciliation_required"
        elif outcome == "permanent":
            row.status = "failed"
            row.ambiguous_since = None
        elif (outcome == "ambiguous" or claim.previously_ambiguous) and (
            now >= claim.ambiguous_since + AMBIGUOUS_RETRY_WINDOW
        ):
            row.status = "reconciliation_required"
            row.last_error = "idempotency_window_elapsed"
        else:
            if outcome == "temporary" and not claim.previously_ambiguous:
                row.ambiguous_since = None
            row.status = "pending"
            delay = RETRY_MINUTES[min(claim.attempt, len(RETRY_MINUTES)) - 1]
            row.next_attempt_at = now + timedelta(minutes=delay)
        return row.status


def _send(db: Session, notification_id: int, claim: Claim, transport, *, clock) -> str:
    provider_message_id = None
    try:
        if clock() >= claim.ambiguous_since + AMBIGUOUS_RETRY_WINDOW:
            outcome = "idempotency_window_elapsed"
        else:
            provider_message_id = transport.send(claim.message).provider_message_id
            outcome = "accepted"
    except EmailTransportIdempotencyConflictError:
        outcome = "idempotency_conflict"
    except EmailTransportTransientError:
        outcome = "temporary"
    except EmailTransportDefinitiveError:
        outcome = "permanent"
    except EmailTransportAmbiguousError:
        outcome = "ambiguous"
    return _finish(
        db,
        notification_id,
        claim,
        outcome=outcome,
        provider_message_id=provider_message_id,
        clock=clock,
    )


def _dispatch_pass(db: Session, *, dry_run: bool, clock) -> dict:
    now = clock()
    with db.begin():
        candidates = read_dispatch_candidates(
            db,
            now=now,
            ambiguous_before=now - AMBIGUOUS_RETRY_WINDOW,
            limit=MAX_NOTIFICATIONS,
        )
    results: Counter[str] = Counter()
    attempted = 0
    if not dry_run:
        transport = ResendEmailTransport()
        for notification_id in candidates:
            claim = _claim(db, notification_id, clock=clock)
            if isinstance(claim, Claim):
                attempted += 1
                results[_send(db, notification_id, claim, transport, clock=clock)] += 1
            else:
                results[claim] += 1
    return {
        "status": "dry_run" if dry_run else "completed",
        "selected_notifications": len(candidates),
        "attempted": attempted,
        "by_result": dict(results),
    }

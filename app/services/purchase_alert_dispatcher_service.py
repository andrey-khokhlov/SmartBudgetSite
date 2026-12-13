from collections import Counter
from collections.abc import Callable, Sequence
from contextlib import nullcontext
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import partial

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.feedback_notification import FeedbackNotification
from app.models.lava_top_batch_recovery import (
    ProviderRecoveryIncident,
    ProviderRecoveryNotification,
)
from app.models.purchase_delivery_incident import CALENDLY_SHARE_PROVISIONING_FAILED
from app.models.purchase_delivery_notification import PurchaseDeliveryNotification
from app.repositories.feedback_notification_repository import (
    lock_feedback_notifications,
    read_feedback_dispatch_candidates,
)
from app.repositories.lava_top_payment_recovery_repository import lock_recovery_pass
from app.repositories.purchase_delivery_notification_repository import (
    lock_dispatch_incident,
    read_dispatch_candidates,
)
from app.services.purchase_alert_transport import send_smtp_alert, send_telegram_alert
from app.services.purchase_delivery_notification_service import (
    materialize_purchase_delivery_notifications,
)

MAX_INCIDENTS = 20
MAX_FEEDBACK = 5
SEND_LEASE = timedelta(minutes=2)
DISPATCH_LOCK_ID = 812194340104
FEEDBACK_DISPATCH_LOCK_ID = 812194340110
RETRY_MINUTES = (1, 2, 5, 15, 30, 60)


@dataclass(frozen=True)
class Claim:
    channel: str
    attempt: int
    message: str


@dataclass(frozen=True)
class AlertTarget:
    entries: Sequence[
        PurchaseDeliveryNotification
        | FeedbackNotification
        | ProviderRecoveryNotification
    ]
    message: str
    skip_reason: str | None = None


def _utc(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def _skip(entries, reason: str) -> None:
    for entry in entries:
        if entry.status not in {"delivered", "skipped"}:
            entry.status = "skipped"
            entry.skip_reason = reason


def _lock_purchase_alert(db: Session, incident_id: int) -> AlertTarget | None:
    incident, entries = lock_dispatch_incident(db, incident_id)
    if incident is None:
        return None
    subject = ""
    if incident.kind == CALENDLY_SHARE_PROVISIONING_FAILED:
        subject = f"\nSale #{incident.sale_id} · Consultation entitlement #{incident.subject_id}"
    return AlertTarget(
        entries,
        f"SmartBudget incident #{incident.id} · {incident.kind} · "
        f"{incident.severity}\n"
        f"First detected {_utc(incident.first_detected_at).isoformat()}{subject}",
        "incident_resolved" if incident.resolved_at is not None else None,
    )


def _lock_feedback_alert(db: Session, feedback_id: int) -> AlertTarget | None:
    entries = lock_feedback_notifications(db, feedback_id)
    if not entries:
        return None
    return AlertTarget(
        entries,
        f"SmartBudget Feedback #{feedback_id} · Purchase and download support\n"
        "Review Feedback in Admin.",
    )


def _lock_provider_alert(db: Session, incident_id: int) -> AlertTarget | None:
    incident, entries = lock_dispatch_incident(
        db,
        incident_id,
        incident_model=ProviderRecoveryIncident,
        notification_model=ProviderRecoveryNotification,
    )
    if incident is None:
        return None
    return AlertTarget(
        entries,
        f"SmartBudget provider incident #{incident.id} · {incident.provider} · {incident.condition}\n"
        f"First detected {_utc(incident.first_detected_at).isoformat()}",
        "incident_resolved" if incident.resolved_at is not None else None,
    )


def _claim(
    db: Session,
    target_id: int,
    *,
    clock,
    attempted: set[str],
    lock_target=_lock_purchase_alert,
) -> Claim | None:
    with db.begin():
        target = lock_target(db, target_id)
        if target is None:
            return None
        entries = target.entries
        now = clock()
        if any(
            row.status == "sending" and _utc(row.next_attempt_at) > now
            for row in entries
        ):
            return None
        if any(row.status == "delivered" for row in entries):
            _skip(entries, "other_channel_succeeded")
            return None
        if target.skip_reason is not None:
            _skip(entries, target.skip_reason)
            return None
        for row in sorted(entries, key=lambda entry: entry.channel != "telegram"):
            if row.channel in attempted or row.status not in {"pending", "sending"}:
                continue
            if _utc(row.next_attempt_at) > now:
                continue
            row.status = "sending"
            row.attempt_count += 1
            row.last_attempt_at = now
            row.next_attempt_at = now + SEND_LEASE
            return Claim(row.channel, row.attempt_count, target.message)
    return None


def _finish(
    db: Session,
    target_id: int,
    claim: Claim,
    outcome: str | None,
    *,
    clock,
    lock_target=_lock_purchase_alert,
) -> str:
    with db.begin():
        target = lock_target(db, target_id)
        if target is None:
            return "stale_claim"
        entries = target.entries
        row = next((entry for entry in entries if entry.channel == claim.channel), None)
        if row is None or row.status != "sending" or row.attempt_count != claim.attempt:
            return "stale_claim"
        now = clock()
        if outcome is None:
            row.status = "delivered"
            row.delivered_at = now
            _skip(entries, "other_channel_succeeded")
        else:
            row.last_error = outcome
            if outcome in {"configuration", "permanent"}:
                row.status = "failed"
            else:
                row.status = "pending"
                delay = RETRY_MINUTES[min(row.attempt_count, len(RETRY_MINUTES)) - 1]
                row.next_attempt_at = now + timedelta(minutes=delay)
        return row.status


def dispatch_purchase_alerts(
    db: Session,
    *,
    dry_run: bool = False,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> dict:
    return _dispatch_with_lock(
        db,
        DISPATCH_LOCK_ID,
        _dispatch_purchase_pass,
        dry_run=dry_run,
        clock=clock,
        enabled=settings.PURCHASE_ALERT_DELIVERY_ENABLED,
    )


def dispatch_feedback_alerts(
    db: Session,
    *,
    dry_run: bool = False,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> dict:
    return _dispatch_with_lock(
        db,
        FEEDBACK_DISPATCH_LOCK_ID,
        _dispatch_feedback_pass,
        dry_run=dry_run,
        clock=clock,
        enabled=settings.PURCHASE_ALERT_DELIVERY_ENABLED,
    )


def _dispatch_with_lock(
    db: Session, lock_id: int, run_pass, *, dry_run: bool, clock, enabled: bool
) -> dict:
    if not dry_run and not enabled:
        return {"status": "disabled", "attempted": 0}
    engine = db.get_bind()
    lock = (
        lock_recovery_pass(engine, lock_id=lock_id)
        if not dry_run and engine.dialect.name == "postgresql"
        else nullcontext(True)
    )
    with lock as acquired:
        if not acquired:
            return {"status": "already_running", "attempted": 0}
        return run_pass(db, dry_run=dry_run, clock=clock)


def _dispatch_purchase_pass(db: Session, *, dry_run: bool, clock) -> dict:
    created = 0 if dry_run else materialize_purchase_delivery_notifications(db)
    with db.begin():
        candidates = read_dispatch_candidates(db, now=clock(), limit=MAX_INCIDENTS)
        provider_candidates = read_dispatch_candidates(
            db,
            now=clock(),
            limit=MAX_INCIDENTS,
            incident=ProviderRecoveryIncident,
            notification=ProviderRecoveryNotification,
        )
    results = (
        Counter()
        if dry_run
        else _send_due_alerts(
            db, candidates, _lock_purchase_alert, send_smtp_alert, clock=clock
        )
    )
    summary = {
        "status": "dry_run" if dry_run else "completed",
        "materialized": created,
        "selected_incidents": len(candidates),
        "attempted": sum(results.values()),
        "by_result": dict(results),
    }
    if provider_candidates:
        provider_results = (
            Counter()
            if dry_run
            else _send_due_alerts(
                db,
                provider_candidates,
                _lock_provider_alert,
                partial(send_smtp_alert, subject="SmartBudget provider recovery alert"),
                clock=clock,
            )
        )
        summary["provider_recovery"] = {
            "selected_incidents": len(provider_candidates),
            "attempted": sum(provider_results.values()),
            "by_result": dict(provider_results),
        }
    return summary


def _dispatch_feedback_pass(db: Session, *, dry_run: bool, clock) -> dict:
    with db.begin():
        candidates = read_feedback_dispatch_candidates(
            db, now=clock(), limit=MAX_FEEDBACK
        )
    results = (
        Counter()
        if dry_run
        else _send_due_alerts(
            db,
            candidates,
            _lock_feedback_alert,
            partial(send_smtp_alert, subject="SmartBudget feedback alert"),
            clock=clock,
        )
    )
    return {
        "status": "dry_run" if dry_run else "completed",
        "selected_feedback": len(candidates),
        "attempted": sum(results.values()),
        "by_result": dict(results),
    }


def _send_due_alerts(
    db: Session, candidates: list[int], lock_target, send_smtp, *, clock
):
    results: Counter[str] = Counter()
    senders = {"telegram": send_telegram_alert, "smtp": send_smtp}
    for target_id in candidates:
        attempted: set[str] = set()
        for _ in senders:
            claim = _claim(
                db, target_id, clock=clock, attempted=attempted, lock_target=lock_target
            )
            if claim is None:
                break
            attempted.add(claim.channel)
            outcome = senders[claim.channel](claim.message)
            if outcome not in {
                None,
                "configuration",
                "permanent",
                "temporary",
                "ambiguous",
            }:
                outcome = "ambiguous"
            result = _finish(
                db, target_id, claim, outcome, clock=clock, lock_target=lock_target
            )
            results[result] += 1
            if result in {"delivered", "stale_claim"}:
                break
    return results

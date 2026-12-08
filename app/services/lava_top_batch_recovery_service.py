from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.enums import PaymentStatus
from app.repositories.lava_top_batch_recovery_repository import (
    get_checkpoint,
    has_open_evidence,
    initialize_checkpoint,
    observe_incident,
    record_evidence,
)
from app.repositories.lava_top_payment_recovery_repository import (
    clear_cooldown,
    get_cooldown,
)
from app.repositories.sales_repository import get_sale_for_payment_reconciliation
from app.schemas.webhooks import NormalizedPaymentEvent, PaymentOutcome
from app.services.lava_top.client import (
    LavaTopCompletedInvoice,
    LavaTopCompletedPage,
    LavaTopRequestError,
    LavaTopResponseError,
    list_completed_invoices,
)
from app.services.payment_delivery_orchestration_service import (
    reconcile_payment_and_deliver,
)
from app.services.payment_reconciliation_service import PaymentReconciliationError

DAY = timedelta(days=1)
MAX_LAG = 2 * DAY
PAGE_SIZE = 20
UNKNOWN_OWNERSHIP = "unknown_ownership"
CONFLICT = "payment_evidence_conflict"
API_CONTRACT = "api_contract_violation"
SEMANTIC_CONTRACT = "semantic_contract_violation"
MISSING_CONTROL = "missing_control"
UNAVAILABLE = "provider_unavailable"


class BatchBudgetExhausted(Exception):
    pass


class ControlCheckFailed(Exception):
    def __init__(self, condition: str):
        self.condition = condition


@dataclass(frozen=True)
class BatchWindow:
    begin: datetime
    end: datetime


@dataclass
class RequestBudget:
    remaining: int
    deadline: float
    elapsed_clock: Callable[[], float]

    def check_time(self) -> None:
        if self.elapsed_clock() >= self.deadline:
            raise BatchBudgetExhausted

    def use_request(self) -> None:
        self.check_time()
        if self.remaining < 1:
            raise BatchBudgetExhausted
        self.remaining -= 1


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def _window(
    now: datetime, start: datetime, completed: datetime | None
) -> BatchWindow | None:
    cursor = _utc(completed or start)
    cutoff = datetime.combine(_utc(now).date(), time.min, tzinfo=UTC)
    if cursor >= cutoff:
        return None
    return BatchWindow(max(_utc(start), cursor - DAY), min(cursor + DAY, cutoff))


def plan_batch(db: Session, *, now: datetime) -> tuple[BatchWindow | None, bool]:
    """Initialize/check durable progress and decide whether aged fallback is needed."""
    if settings.LAVA_TOP_BATCH_MODE == "disabled":
        return None, True
    with db.begin():
        checkpoint = get_checkpoint(db)
        if checkpoint is None:
            assert settings.LAVA_TOP_BATCH_START_DATE is not None
            start = datetime.combine(
                settings.LAVA_TOP_BATCH_START_DATE, time.min, tzinfo=UTC
            )
            checkpoint = initialize_checkpoint(db, start_at=start, now=now)
        window = _window(now, checkpoint.start_at, checkpoint.completed_through)
        progress = _utc(checkpoint.last_success_at or checkpoint.created_at)
        observe_incident(
            db,
            "checkpoint_lag",
            present=window is not None and now - progress >= MAX_LAG,
            now=now,
        )
        for condition in (UNKNOWN_OWNERSHIP, CONFLICT):
            observe_incident(
                db, condition, present=has_open_evidence(db, condition), now=now
            )
        healthy = (
            checkpoint.completed_through is not None
            and now - _utc(checkpoint.completed_through) < MAX_LAG
            and checkpoint.last_error is None
        )
        return window, settings.LAVA_TOP_BATCH_MODE != "active" or not healthy


def read_window(
    window: BatchWindow,
    *,
    lookup: Callable[..., LavaTopCompletedPage],
    budget: RequestBudget,
    control_id: str | None = None,
) -> list[LavaTopCompletedInvoice]:
    invoices: dict[str, LavaTopCompletedInvoice] = {}
    page_number = 1
    total = None
    while True:
        budget.use_request()
        page = lookup(window.begin, window.end, page=page_number, size=PAGE_SIZE)
        if total is None:
            total = page.total
        remaining = max(total - (page_number - 1) * PAGE_SIZE, 0)
        if (
            page.page != page_number
            or page.total != total
            or page.size not in {PAGE_SIZE, len(page.items)}
            or len(page.items) != min(remaining, PAGE_SIZE)
        ):
            raise LavaTopResponseError(
                "Lava.top returned inconsistent invoice pagination."
            )
        for invoice in page.items:
            key = invoice.invoice_id.lower()
            if key in invoices or (
                key != control_id
                and not window.begin <= invoice.executed_at <= window.end
            ):
                raise LavaTopResponseError(
                    "Lava.top returned duplicate or out-of-window invoice evidence."
                )
            invoices[key] = invoice
        if len(invoices) == total:
            return list(invoices.values())
        if total - len(invoices) > budget.remaining * PAGE_SIZE:
            raise BatchBudgetExhausted
        page_number += 1


def verify_control(
    *, lookup: Callable[..., LavaTopCompletedPage], budget: RequestBudget
) -> None:
    control = settings.LAVA_TOP_BATCH_CONTROL_INVOICE
    created = settings.LAVA_TOP_BATCH_CONTROL_CREATED_AT
    executed = settings.LAVA_TOP_BATCH_CONTROL_EXECUTED_AT
    assert control is not None and created is not None and executed is not None
    control_id = str(control)
    created, executed = _utc(created), _utc(executed)
    radius = min(timedelta(minutes=1), (executed - created) / 3)
    if not radius:
        raise ControlCheckFailed(MISSING_CONTROL)
    creation = read_window(
        BatchWindow(created - radius, created + radius),
        lookup=lookup,
        budget=budget,
        control_id=control_id,
    )
    if any(invoice.invoice_id.lower() == control_id for invoice in creation):
        raise ControlCheckFailed(SEMANTIC_CONTRACT)
    execution = read_window(
        BatchWindow(executed - radius, executed + radius),
        lookup=lookup,
        budget=budget,
        control_id=control_id,
    )
    match = next(
        (invoice for invoice in execution if invoice.invoice_id.lower() == control_id),
        None,
    )
    if match is None:
        raise ControlCheckFailed(MISSING_CONTROL)
    if match.executed_at != executed:
        raise ControlCheckFailed(SEMANTIC_CONTRACT)


def record_batch_failure(db: Session, condition: str, *, now: datetime) -> None:
    with db.begin():
        checkpoint = get_checkpoint(db)
        assert checkpoint is not None
        checkpoint.last_error = condition
        checkpoint.last_attempt_at = now
        if condition == UNAVAILABLE:
            checkpoint.provider_failure_streak = min(
                checkpoint.provider_failure_streak + 1, 3
            )
            if checkpoint.provider_failure_streak >= 3:
                observe_incident(db, condition, present=True, now=now)
        elif condition in {API_CONTRACT, MISSING_CONTROL, SEMANTIC_CONTRACT}:
            checkpoint.provider_failure_streak = 0
            observe_incident(db, condition, present=True, now=now)
        if condition in {MISSING_CONTROL, SEMANTIC_CONTRACT}:
            other = (
                SEMANTIC_CONTRACT if condition == MISSING_CONTROL else MISSING_CONTROL
            )
            observe_incident(db, other, present=False, now=now)


def _store_evidence(
    db: Session,
    invoice: LavaTopCompletedInvoice,
    condition: str,
    *,
    sale_id: int | None,
    now: datetime,
) -> None:
    record_evidence(
        db,
        invoice_id=invoice.invoice_id.lower(),
        condition=condition,
        sale_id=sale_id,
        executed_at=invoice.executed_at,
        amount=invoice.amount,
        currency=invoice.currency,
        now=now,
    )
    db.flush()
    observe_incident(db, condition, present=has_open_evidence(db, condition), now=now)


def _process_payment(
    db: Session, invoice: LavaTopCompletedInvoice, *, now: datetime
) -> str:
    sale = get_sale_for_payment_reconciliation(
        db, payment_provider="lava_top", external_payment_id=invoice.invoice_id
    )
    sale_id = sale.id if sale else None
    if sale is None:
        outcome = UNKNOWN_OWNERSHIP
    elif sale.amount != invoice.amount or sale.currency.upper() != invoice.currency:
        outcome = CONFLICT
    elif sale.payment_status in {PaymentStatus.PAID, PaymentStatus.REFUNDED}:
        outcome = f"already_{sale.payment_status}"
    elif sale.payment_status == PaymentStatus.PENDING:
        event = NormalizedPaymentEvent(
            provider="lava_top",
            external_payment_id=invoice.invoice_id,
            outcome=PaymentOutcome.SUCCESS,
            amount=invoice.amount,
            currency=invoice.currency,
        )
        try:
            reconcile_payment_and_deliver(db, event, expected_sale_id=sale.id)
            return "recovered"
        except PaymentReconciliationError:
            db.rollback()
            outcome = CONFLICT
    else:
        outcome = CONFLICT
    if outcome in {UNKNOWN_OWNERSHIP, CONFLICT}:
        _store_evidence(db, invoice, outcome, sale_id=sale_id, now=now)
    db.commit()
    return outcome


def run_batch_window(
    db: Session,
    window: BatchWindow,
    *,
    lookup: Callable[..., LavaTopCompletedPage],
    budget: RequestBudget,
    clock: Callable[[], datetime],
) -> dict:
    results: Counter[str] = Counter()
    try:
        verify_control(lookup=lookup, budget=budget)
        invoices = read_window(window, lookup=lookup, budget=budget)
        # A malformed or incomplete page sequence has no fulfillment side effects.
        for invoice in invoices:
            budget.check_time()
            try:
                results[_process_payment(db, invoice, now=clock())] += 1
            finally:
                if db.in_transaction():
                    db.rollback()

        now = clock()
        with db.begin():
            checkpoint = get_checkpoint(db)
            assert checkpoint is not None
            clear_cooldown(db)
            for condition in (
                API_CONTRACT,
                SEMANTIC_CONTRACT,
                MISSING_CONTROL,
                UNAVAILABLE,
                "checkpoint_lag",
            ):
                observe_incident(db, condition, present=False, now=now)
            checkpoint.completed_through = window.end
            checkpoint.last_attempt_at = now
            checkpoint.last_success_at = now
            checkpoint.last_error = None
            checkpoint.provider_failure_streak = 0
    except ControlCheckFailed as exc:
        status = exc.condition
    except LavaTopResponseError:
        status = API_CONTRACT
    except BatchBudgetExhausted:
        status = "request_budget_exhausted"
    except LavaTopRequestError:
        # The recovery pass owns provider cooldown and retry handling.
        raise
    except Exception:
        status = "processing_failed"
    else:
        return {
            "status": "completed",
            "completed_through": window.end.isoformat(),
            "by_outcome": dict(results),
        }
    try:
        db.rollback()
        record_batch_failure(db, status, now=clock())
    except Exception:
        return {"status": "failure_state_unavailable", "by_outcome": dict(results)}
    return {"status": status, "by_outcome": dict(results)}


def preview_batch(db: Session, *, budget: RequestBudget, now: datetime) -> dict:
    """Read and validate the first or next window without moving state or fulfilling."""
    if settings.LAVA_TOP_BATCH_MODE == "disabled":
        return {"status": "disabled"}
    with db.begin():
        cooldown = get_cooldown(db)
        if cooldown is not None and _utc(cooldown.until) > now:
            return {"status": "cooldown"}
        checkpoint = get_checkpoint(db)
        assert settings.LAVA_TOP_BATCH_START_DATE is not None
        start = (
            checkpoint.start_at
            if checkpoint
            else datetime.combine(
                settings.LAVA_TOP_BATCH_START_DATE, time.min, tzinfo=UTC
            )
        )
        window = _window(
            now, start, checkpoint.completed_through if checkpoint else None
        )
    verify_control(lookup=list_completed_invoices, budget=budget)
    if window is None:
        return {"status": "validated", "completed_invoices": None}
    invoices = read_window(window, lookup=list_completed_invoices, budget=budget)
    return {
        "status": "validated",
        "completed_invoices": len(invoices),
        "begin": window.begin.isoformat(),
        "end": window.end.isoformat(),
    }

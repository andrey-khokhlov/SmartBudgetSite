from datetime import UTC, datetime, timedelta
from typing import NamedTuple

from app.models.enums import PaymentCheckResult, PaymentStatus
from app.models.sale import Sale
from app.repositories.sales_repository import PAYMENT_REVIEW_OUTCOMES


class PaymentNote(NamedTuple):
    label: str
    attention: bool = False


def describe_admin_payment(
    sale: Sale, recovery_outcome: str | None, batch_conflict: bool, *, now: datetime
) -> PaymentNote | None:
    if batch_conflict:
        return PaymentNote("Review payment evidence", attention=True)
    if sale.payment_status != PaymentStatus.PENDING:
        return None
    if (
        sale.payment_provider == "lava_top"
        and recovery_outcome in PAYMENT_REVIEW_OUTCOMES
    ):
        return PaymentNote("Review payment evidence", attention=True)
    if sale.payment_last_check_result == PaymentCheckResult.NON_TERMINAL or (
        sale.payment_provider == "lava_top" and recovery_outcome == "non_terminal"
    ):
        return PaymentNote("Provider reported payment pending")
    created_at = sale.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=UTC)
    if created_at <= now - timedelta(hours=24):
        return PaymentNote("No confirmed payment")
    return PaymentNote("Awaiting payment")

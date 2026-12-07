from dataclasses import dataclass
from datetime import UTC, datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.sale_reference import SALE_REFERENCE_PATTERN
from app.models.enums import PaymentStatus, SaleItemType
from app.models.feedback import FeedbackMessage
from app.models.purchase_access_recovery import PurchaseAccessRecovery
from app.models.sale import Sale
from app.repositories.purchase_access_recovery_repository import list_recent_recoveries
from app.repositories.sales_repository import get_sale_by_reference
from app.services.download_entitlement_service import (
    get_download_entitlement_by_support_reference,
    matches_purchased_release,
    validate_download_entitlement,
)
from app.services.purchase_access_recovery_service import recovery_admin_state
from app.services.support_reference_service import is_valid_download_support_reference


@dataclass(frozen=True)
class ReferenceMatch:
    sale: Sale | None
    guidance: str


@dataclass(frozen=True)
class DownloadAccess:
    item_name: str
    state: str
    guidance: str
    expires_at: datetime | None = None
    attempts: int | None = None
    allowance: int | None = None
    remaining: int | None = None
    release_version: str | None = None
    available: bool = False


@dataclass(frozen=True)
class PurchaseContext:
    sale: Sale
    emails_differ: bool
    payment_guidance: str
    downloads: list[DownloadAccess]
    recovery: PurchaseAccessRecovery | None
    history: list[PurchaseAccessRecovery]
    recovery_ineligible: str | None
    preparation_blocked: str | None
    download_available: bool


def resolve_feedback_reference(db: Session, item: FeedbackMessage) -> ReferenceMatch:
    reference = item.support_reference
    if not reference:
        return ReferenceMatch(
            None, "No reference was supplied. Check the purchase email."
        )

    if SALE_REFERENCE_PATTERN.fullmatch(reference):
        sale = get_sale_by_reference(db, reference)
        if sale is not None:
            return ReferenceMatch(sale, "Matched the stored purchase reference.")
    elif is_valid_download_support_reference(reference):
        grant = get_download_entitlement_by_support_reference(db, reference)
        if grant is not None:
            sale_item = grant.sale_item
            if (
                sale_item is None
                or sale_item.sale is None
                or sale_item.item_type != SaleItemType.PRODUCT
                or not matches_purchased_release(sale_item, grant)
            ):
                return ReferenceMatch(
                    None,
                    "The download reference has inconsistent fulfillment. "
                    "Check the purchase email and follow G13D reconciliation.",
                )
            return ReferenceMatch(
                sale_item.sale, "Matched the stored download reference."
            )
    else:
        return ReferenceMatch(
            None, "The stored reference is malformed. Check the purchase email."
        )

    return ReferenceMatch(
        None,
        "No purchase matched the stored reference. Check the reference or purchase email.",
    )


def _payment_guidance(sale: Sale) -> str:
    if sale.payment_status == PaymentStatus.REFUNDED:
        return "Review the refund in Sale Detail. Access recovery is unavailable."
    if sale.refund_operation is not None:
        return "Review the existing refund operation in Sale Detail. Access recovery is unavailable."
    if sale.payment_status == PaymentStatus.PENDING:
        return "Review provider evidence and follow the existing payment reconciliation procedure."
    if sale.payment_status == PaymentStatus.FAILED:
        return "Review the failed payment in the provider dashboard and communicate the outcome."
    if sale.payment_status == PaymentStatus.PAID:
        return "The local Sale is paid. Verify provider evidence independently before preparing recovery."
    return "Review the payment state in Sale Detail and with the provider."


_DOWNLOAD_GUIDANCE = {
    "Download link has expired.": (
        "Expired",
        "Consider access recovery if the Sale is eligible.",
    ),
    "Download attempt limit has been reached.": (
        "Attempts exhausted",
        "Check the reported failure and consider access recovery if eligible.",
    ),
    "Download link has been cancelled.": (
        "Unavailable",
        "Review the payment, refund and access state in Sale Detail.",
    ),
    "This download has already been completed.": (
        "Marked completed",
        "Review the existing entitlement state before taking action.",
    ),
}


def _download_access(sale: Sale, now: datetime) -> list[DownloadAccess]:
    result = []
    for item in sale.items:
        if item.item_type != SaleItemType.PRODUCT:
            continue
        grant = item.download_entitlement
        if grant is None or not matches_purchased_release(item, grant):
            result.append(
                DownloadAccess(
                    item.item_name,
                    (
                        "Entitlement missing"
                        if grant is None
                        else "Entitlement inconsistent"
                    ),
                    "Follow G13D incident investigation and fulfillment reconciliation.",
                )
            )
            continue

        try:
            validate_download_entitlement(grant, now=now)
        except HTTPException as exc:
            state, guidance = _DOWNLOAD_GUIDANCE.get(
                exc.detail, ("Unavailable", "Review the entitlement in Sale Detail.")
            )
        else:
            state = "Active"
            guidance = "Investigate the reported issue before replacing a valid token."
        allowance = settings.DOWNLOAD_MAX_ATTEMPTS
        result.append(
            DownloadAccess(
                item_name=item.item_name,
                state=state,
                guidance=guidance,
                expires_at=grant.expires_at,
                attempts=grant.attempt_count,
                allowance=allowance,
                remaining=max(0, allowance - grant.attempt_count),
                release_version=grant.release.version,
                available=state == "Active",
            )
        )
    return result


def describe_feedback_purchase(
    db: Session, item: FeedbackMessage, sale: Sale, *, now: datetime | None = None
) -> PurchaseContext:
    recovery, ineligible, blocked = recovery_admin_state(db, sale)
    downloads = _download_access(sale, now or datetime.now(UTC))
    return PurchaseContext(
        sale=sale,
        emails_differ=(item.email or "").strip().casefold()
        != sale.customer_email.strip().casefold(),
        payment_guidance=_payment_guidance(sale),
        downloads=downloads,
        recovery=recovery,
        history=list_recent_recoveries(db, sale.id, limit=5) if recovery else [],
        recovery_ineligible=ineligible,
        preparation_blocked=blocked,
        download_available=any(access.available for access in downloads),
    )

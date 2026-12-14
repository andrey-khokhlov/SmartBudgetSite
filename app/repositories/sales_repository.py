from sqlalchemy import and_, func, or_, select
from sqlalchemy.engine import Row
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.enums import PaymentStatus
from app.models.lava_top_batch_recovery import LavaTopBatchEvidence
from app.models.lava_top_payment_recovery import LavaTopPaymentRecovery
from app.models.purchase_email_delivery import PurchaseEmailDelivery
from app.models.sale import Sale
from app.models.sale_item import SaleItem

PAYMENT_REVIEW_OUTCOMES = (
    "review_invoice_evidence",
    "review_provider_failed",
    "review_reconciliation",
)


def get_sale_by_reference(db: Session, reference: str) -> Sale | None:
    return db.scalar(select(Sale).where(Sale.sale_reference == reference))


def list_sales_for_purchase_email(
    db: Session, email: str, *, limit: int, offset: int
) -> list[Sale]:
    return list(
        db.scalars(
            select(Sale)
            .options(selectinload(Sale.items))
            .where(func.lower(Sale.customer_email) == email)
            .order_by(Sale.created_at.desc(), Sale.id.desc())
            .offset(offset)
            .limit(limit)
        )
    )


def list_paid_product_purchases_for_email(
    db: Session,
    email: str,
) -> list[SaleItem]:
    stmt = (
        select(SaleItem)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .options(joinedload(SaleItem.product))
        .where(
            Sale.customer_email == email,
            Sale.payment_status == PaymentStatus.PAID,
            SaleItem.item_type == "product",
            SaleItem.product_id.is_not(None),
        )
        .order_by(Sale.created_at.asc(), SaleItem.id.asc())
    )

    return list(db.execute(stmt).scalars().all())


def list_admin_sales(
    db: Session,
    status: str | None = None,
    customer_email: str | None = None,
    item_type: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Row]:
    """
    Return recent sales with purchased items for admin backoffice.

    Business rules:
    - Admin sales view starts as read-only operational visibility.
    - Sale is an order header.
    - SaleItem rows are the source of truth for purchased products/services.
    - Newest sales are shown first.
    - MVP list is intentionally limited to avoid loading unbounded history.

    Side effects:
    - None. Read-only query.

    Invariants / restrictions:
    - Does not mutate payment or fulfillment state.
    - Legacy sales.product_id must not be used for ownership display.
    """

    batch_conflict = (
        select(LavaTopBatchEvidence.invoice_id)
        .where(
            Sale.payment_provider == "lava_top",
            LavaTopBatchEvidence.sale_id == Sale.id,
            LavaTopBatchEvidence.invoice_id == func.lower(Sale.external_payment_id),
            LavaTopBatchEvidence.condition == "payment_evidence_conflict",
            LavaTopBatchEvidence.reviewed_at.is_(None),
        )
        .exists()
    )
    individual_review = and_(
        Sale.payment_status == PaymentStatus.PENDING,
        Sale.payment_provider == "lava_top",
        LavaTopPaymentRecovery.last_outcome.in_(PAYMENT_REVIEW_OUTCOMES),
    )
    stmt = (
        select(Sale, LavaTopPaymentRecovery.last_outcome, batch_conflict)
        .outerjoin(LavaTopPaymentRecovery, LavaTopPaymentRecovery.sale_id == Sale.id)
        .options(
            selectinload(Sale.items),
            joinedload(Sale.purchase_email_delivery),
        )
    )

    if status in {None, "commercial"}:
        stmt = stmt.where(
            Sale.payment_status.in_((PaymentStatus.PAID, PaymentStatus.REFUNDED))
        )
    elif status == "attention":
        stmt = stmt.where(or_(individual_review, batch_conflict))
    elif status not in {"", "all"}:
        stmt = stmt.where(Sale.payment_status == status)

    if customer_email:
        normalized_customer_email = customer_email.strip().lower()

        if normalized_customer_email:
            stmt = stmt.where(
                Sale.customer_email.ilike(f"%{normalized_customer_email}%")
            )

    if item_type:
        normalized_item_type = item_type.strip().lower()

        if normalized_item_type in {"product", "service"}:
            stmt = stmt.where(
                Sale.items.any(SaleItem.item_type == normalized_item_type)
            )

    stmt = (
        stmt.order_by(Sale.created_at.desc(), Sale.id.desc())
        .offset(offset)
        .limit(limit)
    )

    return list(db.execute(stmt).all())


def get_sale_payment_result(
    db: Session, *, payment_provider: str, external_payment_id: str
) -> Row[tuple[str, str | None]] | None:
    """Read payment and delivery states for an exact provider invoice."""
    stmt = (
        select(Sale.payment_status, PurchaseEmailDelivery.status.label("email_status"))
        .outerjoin(Sale.purchase_email_delivery)
        .where(
            Sale.payment_provider == payment_provider,
            Sale.external_payment_id == external_payment_id,
        )
        .execution_options(autoflush=False)
    )
    return db.execute(stmt).one_or_none()


def get_sale_for_payment_reconciliation(
    db: Session,
    *,
    payment_provider: str,
    external_payment_id: str,
) -> Sale | None:
    """Resolve and lock one provider-owned Sale for payment reconciliation."""

    stmt = (
        select(Sale)
        .options(
            selectinload(Sale.items).joinedload(SaleItem.service_addon),
            selectinload(Sale.items).joinedload(SaleItem.consultation_entitlement),
            selectinload(Sale.items).joinedload(SaleItem.download_entitlement),
            selectinload(Sale.purchase_email_delivery),
        )
        .where(
            Sale.payment_provider == payment_provider,
            Sale.external_payment_id == external_payment_id,
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    return db.execute(stmt).scalars().unique().one_or_none()

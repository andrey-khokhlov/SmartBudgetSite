from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.feedback import FeedbackMessage
from app.models.product import Product

_PUBLIC_REVIEW_FILTERS = (
    FeedbackMessage.type == "product_feedback",
    FeedbackMessage.is_published.is_(True),
)


class FeedbackAdminRepository:
    """
    Repository for internal feedback backoffice operations.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_feedback(
        self,
        limit: int = 50,
        offset: int = 0,
        *,
        is_resolved: bool | None = None,
        category: str | None = None,
        search: str = "",
    ) -> list[FeedbackMessage]:
        """Return the requested slice of the Admin inbox."""

        stmt = select(FeedbackMessage)
        if is_resolved is not None:
            stmt = stmt.where(FeedbackMessage.is_resolved.is_(is_resolved))
        if category:
            stmt = stmt.where(FeedbackMessage.type == category)
        if search:
            matches = [
                FeedbackMessage.email.icontains(search, autoescape=True),
                FeedbackMessage.subject.icontains(search, autoescape=True),
                FeedbackMessage.support_reference.icontains(search, autoescape=True),
            ]
            feedback_id = search.removeprefix("#")
            if feedback_id.isascii() and feedback_id.isdecimal():
                number = int(feedback_id)
                if number <= 2_147_483_647:
                    matches.append(FeedbackMessage.id == number)
            stmt = stmt.where(or_(*matches))

        stmt = (
            stmt.order_by(
                FeedbackMessage.is_resolved.asc(),
                FeedbackMessage.created_at.desc(),
                FeedbackMessage.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )
        return list(self.db.scalars(stmt))

    def counts_by_resolution(self) -> dict[bool, int]:
        rows = self.db.execute(
            select(FeedbackMessage.is_resolved, func.count()).group_by(
                FeedbackMessage.is_resolved
            )
        )
        return dict(rows.tuples().all())

    def get_feedback_by_id(self, feedback_id: int) -> FeedbackMessage | None:
        """
        Return one feedback message by id, or None if not found.
        """
        stmt = select(FeedbackMessage).where(FeedbackMessage.id == feedback_id)
        return self.db.scalar(stmt)

    def update_resolved_status(
        self,
        feedback_id: int,
        is_resolved: bool,
    ) -> FeedbackMessage | None:
        """
        Update resolved status for one feedback message.
        """
        feedback = self.get_feedback_by_id(feedback_id)
        if feedback is None:
            return None

        feedback.is_resolved = is_resolved
        self.db.commit()
        self.db.refresh(feedback)
        return feedback

    def list_published_product_feedback(self, product_id: int):
        return (
            self.db.query(FeedbackMessage)
            .filter(
                *_PUBLIC_REVIEW_FILTERS,
                FeedbackMessage.product_id == product_id,
            )
            .order_by(FeedbackMessage.published_at.desc())
            .all()
        )

    def has_published_product_feedback(self, product_slug: str) -> bool:
        published_review = (
            select(1)
            .select_from(FeedbackMessage)
            .join(Product, FeedbackMessage.product_id == Product.id)
            .where(*_PUBLIC_REVIEW_FILTERS, Product.slug == product_slug)
            .exists()
        )
        return bool(self.db.scalar(select(published_review)))

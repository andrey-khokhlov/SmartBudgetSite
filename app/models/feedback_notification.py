from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class FeedbackNotification(Base):
    """One durable operator alert obligation per feedback message and channel."""

    __tablename__ = "feedback_notifications"
    __table_args__ = (
        UniqueConstraint(
            "feedback_id", "channel", name="uq_feedback_notification_channel"
        ),
        CheckConstraint(
            "channel IN ('smtp', 'telegram')", name="ck_feedback_notification_channel"
        ),
        CheckConstraint(
            "status IN ('pending', 'sending', 'delivered', 'skipped', 'failed')",
            name="ck_feedback_notification_status",
        ),
        CheckConstraint("attempt_count >= 0", name="ck_feedback_notification_attempts"),
        Index("ix_feedback_notification_due", "status", "next_attempt_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    feedback_id: Mapped[int] = mapped_column(
        ForeignKey("feedback_messages.id", ondelete="RESTRICT")
    )
    channel: Mapped[str] = mapped_column(String(8))
    status: Mapped[str] = mapped_column(String(12), server_default="pending")
    attempt_count: Mapped[int] = mapped_column(server_default="0")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    next_attempt_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_error: Mapped[str | None] = mapped_column(String(24))
    skip_reason: Mapped[str | None] = mapped_column(String(32))

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ConsultationCancellationNotification(Base):
    __tablename__ = "consultation_cancellation_notifications"
    __table_args__ = (
        UniqueConstraint(
            "provider_invitee_uri",
            "recipient_type",
            "recipient_reference",
            name="uq_consultation_cancellation_notification_recipient",
        ),
        CheckConstraint(
            "status IN ('pending', 'sending', 'delivered', 'failed', 'reconciliation_required')",
            name="ck_consultation_cancellation_notification_status",
        ),
        CheckConstraint(
            "attempt_count >= 0",
            name="ck_consultation_cancellation_notification_attempts",
        ),
        Index(
            "ix_consultation_cancellation_notification_due", "status", "next_attempt_at"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_invitee_uri: Mapped[str] = mapped_column(String(500))
    consultant_reference: Mapped[str] = mapped_column(String(80))
    recipient_type: Mapped[str] = mapped_column(String(32))
    recipient_reference: Mapped[str] = mapped_column(String(80))
    recipient_email: Mapped[str] = mapped_column(String(320))
    text_body: Mapped[str] = mapped_column(Text)
    sender_email: Mapped[str | None] = mapped_column(String(320))
    sender_name: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(24), server_default="pending")
    attempt_count: Mapped[int] = mapped_column(server_default="0")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    next_attempt_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    ambiguous_since: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    provider_message_id: Mapped[str | None] = mapped_column(Text)
    last_error: Mapped[str | None] = mapped_column(String(32))

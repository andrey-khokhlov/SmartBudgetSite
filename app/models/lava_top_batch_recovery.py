from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class LavaTopBatchCheckpoint(Base):
    __tablename__ = "lava_top_batch_checkpoint"

    id: Mapped[int] = mapped_column(primary_key=True)
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    completed_through: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_error: Mapped[str | None] = mapped_column(String(40))
    provider_failure_streak: Mapped[int] = mapped_column(server_default="0")


class LavaTopBatchEvidence(Base):
    __tablename__ = "lava_top_batch_evidence"

    invoice_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    condition: Mapped[str] = mapped_column(String(40), primary_key=True)
    sale_id: Mapped[int | None]
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    amount: Mapped[Decimal] = mapped_column(Numeric(24, 8))
    currency: Mapped[str] = mapped_column(String(3))
    first_observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        Index("ix_lava_top_batch_evidence_open", "condition", "reviewed_at"),
    )


class ProviderRecoveryIncident(Base):
    __tablename__ = "provider_recovery_incidents"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str] = mapped_column(String(50))
    condition: Mapped[str] = mapped_column(String(40))
    first_detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        Index(
            "uq_provider_recovery_incident_open",
            "provider",
            "condition",
            unique=True,
            postgresql_where=text("resolved_at IS NULL"),
            sqlite_where=text("resolved_at IS NULL"),
        ),
    )


class ProviderRecoveryNotification(Base):
    __tablename__ = "provider_recovery_notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    incident_id: Mapped[int] = mapped_column(
        ForeignKey("provider_recovery_incidents.id", ondelete="RESTRICT")
    )
    channel: Mapped[str] = mapped_column(String(8))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    attempt_count: Mapped[int] = mapped_column(server_default="0")
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    next_attempt_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(12), server_default="pending")
    last_error: Mapped[str | None] = mapped_column(String(24))
    skip_reason: Mapped[str | None] = mapped_column(String(32))

    __table_args__ = (
        UniqueConstraint(
            "incident_id", "channel", name="uq_provider_recovery_notification_channel"
        ),
        CheckConstraint(
            "channel IN ('smtp', 'telegram')",
            name="ck_provider_recovery_notification_channel",
        ),
        CheckConstraint(
            "status IN ('pending', 'sending', 'delivered', 'skipped', 'failed')",
            name="ck_provider_recovery_notification_status",
        ),
        CheckConstraint(
            "attempt_count >= 0", name="ck_provider_recovery_notification_attempts"
        ),
    )

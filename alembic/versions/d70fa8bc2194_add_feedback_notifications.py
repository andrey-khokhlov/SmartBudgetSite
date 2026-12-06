"""Persist urgent feedback alert obligations."""

import sqlalchemy as sa
from alembic import op

revision = "d70fa8bc2194"
down_revision = "9f3b1a7c2d84"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "feedback_notifications",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "feedback_id",
            sa.Integer,
            sa.ForeignKey("feedback_messages.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("channel", sa.String(8), nullable=False),
        sa.Column("status", sa.String(12), server_default="pending", nullable=False),
        sa.Column("attempt_count", sa.Integer, server_default="0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("last_attempt_at", sa.DateTime(timezone=True)),
        sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("delivered_at", sa.DateTime(timezone=True)),
        sa.Column("last_error", sa.String(24)),
        sa.Column("skip_reason", sa.String(32)),
        sa.UniqueConstraint(
            "feedback_id", "channel", name="uq_feedback_notification_channel"
        ),
        sa.CheckConstraint(
            "channel IN ('smtp', 'telegram')", name="ck_feedback_notification_channel"
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'sending', 'delivered', 'skipped', 'failed')",
            name="ck_feedback_notification_status",
        ),
        sa.CheckConstraint(
            "attempt_count >= 0", name="ck_feedback_notification_attempts"
        ),
    )
    op.create_index(
        "ix_feedback_notification_due",
        "feedback_notifications",
        ["status", "next_attempt_at"],
    )


def downgrade() -> None:
    op.execute("LOCK TABLE feedback_notifications IN ACCESS EXCLUSIVE MODE")
    op.execute("""
        DO $$ BEGIN
            IF EXISTS (SELECT 1 FROM feedback_notifications) THEN
                RAISE EXCEPTION 'Downgrade blocked: feedback notification history exists.';
            END IF;
        END;
        $$
    """)
    op.drop_table("feedback_notifications")

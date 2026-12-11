"""Persist final consultation cancellation notifications."""

import sqlalchemy as sa

from alembic import op

revision = "57bd2a6e804f"
down_revision = "1f52ddcbfa73"
branch_labels = None
depends_on = None

TABLE = "consultation_cancellation_notifications"


def upgrade() -> None:
    op.create_table(
        TABLE,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("provider_invitee_uri", sa.String(500), nullable=False),
        sa.Column("consultant_reference", sa.String(80), nullable=False),
        sa.Column("recipient_type", sa.String(32), nullable=False),
        sa.Column("recipient_reference", sa.String(80), nullable=False),
        sa.Column("recipient_email", sa.String(320), nullable=False),
        sa.Column("text_body", sa.Text, nullable=False),
        sa.Column("sender_email", sa.String(320)),
        sa.Column("sender_name", sa.Text),
        sa.Column("status", sa.String(24), server_default="pending", nullable=False),
        sa.Column("attempt_count", sa.Integer, server_default="0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ambiguous_since", sa.DateTime(timezone=True)),
        sa.Column("delivered_at", sa.DateTime(timezone=True)),
        sa.Column("provider_message_id", sa.Text),
        sa.Column("last_error", sa.String(32)),
        sa.UniqueConstraint(
            "provider_invitee_uri",
            "recipient_type",
            "recipient_reference",
            name="uq_consultation_cancellation_notification_recipient",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'sending', 'delivered', 'failed', 'reconciliation_required')",
            name="ck_consultation_cancellation_notification_status",
        ),
        sa.CheckConstraint(
            "attempt_count >= 0",
            name="ck_consultation_cancellation_notification_attempts",
        ),
    )
    op.create_index(
        "ix_consultation_cancellation_notification_due",
        TABLE,
        ["status", "next_attempt_at"],
    )


def downgrade() -> None:
    op.execute(f"LOCK TABLE {TABLE} IN ACCESS EXCLUSIVE MODE")
    op.execute("""
        DO $$ BEGIN
            IF EXISTS (SELECT 1 FROM consultation_cancellation_notifications) THEN
                RAISE EXCEPTION 'Downgrade blocked: consultation cancellation notification history exists.';
            END IF;
        END $$
    """)
    op.drop_table(TABLE)

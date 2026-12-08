"""Add durable Lava.top batch recovery and provider incident state."""

import sqlalchemy as sa

from alembic import op

revision = "1f52ddcbfa73"
down_revision = "d70fa8bc2194"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "lava_top_batch_checkpoint",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_through", sa.DateTime(timezone=True)),
        sa.Column("last_success_at", sa.DateTime(timezone=True)),
        sa.Column("last_attempt_at", sa.DateTime(timezone=True)),
        sa.Column("last_error", sa.String(40)),
        sa.Column(
            "provider_failure_streak", sa.Integer, server_default="0", nullable=False
        ),
    )
    op.create_table(
        "lava_top_batch_evidence",
        sa.Column("invoice_id", sa.String(36), primary_key=True),
        sa.Column("condition", sa.String(40), primary_key=True),
        sa.Column("sale_id", sa.Integer),
        sa.Column("executed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("amount", sa.Numeric(24, 8), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("first_observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
    )
    op.create_index(
        "ix_lava_top_batch_evidence_open",
        "lava_top_batch_evidence",
        ["condition", "reviewed_at"],
    )
    op.create_table(
        "provider_recovery_incidents",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("provider", sa.String(50), nullable=False),
        sa.Column("condition", sa.String(40), nullable=False),
        sa.Column("first_detected_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True)),
    )
    op.create_index(
        "uq_provider_recovery_incident_open",
        "provider_recovery_incidents",
        ["provider", "condition"],
        unique=True,
        postgresql_where=sa.text("resolved_at IS NULL"),
        sqlite_where=sa.text("resolved_at IS NULL"),
    )
    op.create_table(
        "provider_recovery_notifications",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "incident_id",
            sa.Integer,
            sa.ForeignKey("provider_recovery_incidents.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("channel", sa.String(8), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("attempt_count", sa.Integer, server_default="0", nullable=False),
        sa.Column("last_attempt_at", sa.DateTime(timezone=True)),
        sa.Column(
            "next_attempt_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("delivered_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(12), server_default="pending", nullable=False),
        sa.Column("last_error", sa.String(24)),
        sa.Column("skip_reason", sa.String(32)),
        sa.UniqueConstraint(
            "incident_id", "channel", name="uq_provider_recovery_notification_channel"
        ),
        sa.CheckConstraint(
            "channel IN ('smtp', 'telegram')",
            name="ck_provider_recovery_notification_channel",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'sending', 'delivered', 'skipped', 'failed')",
            name="ck_provider_recovery_notification_status",
        ),
        sa.CheckConstraint(
            "attempt_count >= 0", name="ck_provider_recovery_notification_attempts"
        ),
    )


def downgrade():
    op.execute("""
        DO $$ BEGIN
            IF EXISTS (SELECT 1 FROM lava_top_batch_checkpoint)
               OR EXISTS (SELECT 1 FROM lava_top_batch_evidence)
               OR EXISTS (SELECT 1 FROM provider_recovery_incidents) THEN
                RAISE EXCEPTION 'Lava.top batch recovery history would be lost';
            END IF;
        END $$
    """)
    op.drop_table("provider_recovery_notifications")
    op.drop_table("provider_recovery_incidents")
    op.drop_table("lava_top_batch_evidence")
    op.drop_table("lava_top_batch_checkpoint")

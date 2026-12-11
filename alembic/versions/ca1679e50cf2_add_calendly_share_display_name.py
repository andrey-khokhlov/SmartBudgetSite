"""Record the display name confirmed by Calendly for a Share."""

import sqlalchemy as sa

from alembic import op

revision = "ca1679e50cf2"
down_revision = "57bd2a6e804f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "consultation_entitlements",
        sa.Column("calendly_share_display_name", sa.String(55), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("consultation_entitlements", "calendly_share_display_name")

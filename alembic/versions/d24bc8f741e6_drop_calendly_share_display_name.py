"""Drop the obsolete Calendly Share rename confirmation."""

import sqlalchemy as sa

from alembic import op

revision = "d24bc8f741e6"
down_revision = "ca1679e50cf2"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("consultation_entitlements", "calendly_share_display_name")


def downgrade() -> None:
    op.add_column(
        "consultation_entitlements",
        sa.Column("calendly_share_display_name", sa.String(55), nullable=True),
    )

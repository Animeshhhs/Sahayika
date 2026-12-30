"""Add U-WIN read-back columns and enable pg_trgm on PostgreSQL.

Revision ID: 0003_add_uwin_readback
Revises: 0002_create_cards_and_doses
Create Date: 2026-12-29
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_add_uwin_readback"
down_revision = "0002_create_cards_and_doses"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    op.add_column(
        "cards",
        sa.Column("uwin_entered", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.add_column(
        "cards",
        sa.Column("uwin_readback_json", sa.Text(), nullable=False, server_default="{}"),
    )


def downgrade() -> None:
    op.drop_column("cards", "uwin_readback_json")
    op.drop_column("cards", "uwin_entered")

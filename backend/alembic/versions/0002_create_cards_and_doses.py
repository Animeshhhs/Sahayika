"""Create patients, cards, and doses tables.

Revision ID: 0002_create_cards_and_doses
Revises: 0001_create_users
Create Date: 2026-12-28
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_create_cards_and_doses"
down_revision = "0001_create_users"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "patients",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("child_name", sa.String(length=120), nullable=False),
        sa.Column("mother_name", sa.String(length=120), nullable=False, server_default=""),
        sa.Column("father_name", sa.String(length=120), nullable=False, server_default=""),
        sa.Column("phone", sa.String(length=20), nullable=False, server_default=""),
        sa.Column("dob", sa.String(length=20), nullable=False, server_default=""),
        sa.Column("gender", sa.String(length=20), nullable=False, server_default=""),
        sa.Column("area", sa.String(length=120), nullable=False, server_default=""),
        sa.Column("asha_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_patients_child_name", "patients", ["child_name"])
    op.create_index("ix_patients_phone", "patients", ["phone"])

    op.create_table(
        "cards",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("uploaded_by_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("patient_id", sa.Integer(), sa.ForeignKey("patients.id"), nullable=True),
        sa.Column("image_filename", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False, server_default="needs_review"),
        sa.Column("extracted_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("flagged_fields_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("sheets_synced", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_cards_status", "cards", ["status"])

    op.create_table(
        "doses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "card_id",
            sa.Integer(),
            sa.ForeignKey("cards.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("patient_id", sa.Integer(), sa.ForeignKey("patients.id"), nullable=True),
        sa.Column("vaccine_name", sa.String(length=80), nullable=False),
        sa.Column("date_given", sa.String(length=20), nullable=False, server_default=""),
        sa.Column("verified_by_anm", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_table("doses")
    op.drop_index("ix_cards_status", table_name="cards")
    op.drop_table("cards")
    op.drop_index("ix_patients_phone", table_name="patients")
    op.drop_index("ix_patients_child_name", table_name="patients")
    op.drop_table("patients")

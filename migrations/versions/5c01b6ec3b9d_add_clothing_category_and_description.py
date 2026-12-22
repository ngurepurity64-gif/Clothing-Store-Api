
"""Add clothing category and description.

Revision ID: 5c01b6ec3b9d
Revises: 5f14435d1b50
"""
from alembic import op
import sqlalchemy as sa

revision = "5c01b6ec3b9d"
down_revision = "5f14435d1b50"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())

    columns = {
        column["name"]: column
        for column in inspector.get_columns("clothes")
    }

    if "category" not in columns:
        op.add_column(
            "clothes",
            sa.Column("category", sa.String(length=100), nullable=True),
        )

    if "description" not in columns:
        op.add_column(
            "clothes",
            sa.Column("description", sa.String(length=1000), nullable=True),
        )

    # Only widen existing VARCHAR columns. Never shorten them.
    widen_fields = {
        "name": 100,
        "brand": 100,
        "color": 50,
        "size": 100,
    }

    for field, target_length in widen_fields.items():
        current_column = columns[field]
        current_type = current_column["type"]
        current_length = getattr(current_type, "length", None)

        if current_length is not None and current_length < target_length:
            op.alter_column(
                "clothes",
                field,
                existing_type=current_type,
                type_=sa.String(length=target_length),
                existing_nullable=current_column["nullable"],
            )


def downgrade():
    # Intentionally no automatic downgrade.
    # Existing product data and expanded column lengths must be preserved.
    pass


"""Add promotion fields to orders.

Revision ID: 512cacd33439
Revises: b91d7e2a4c10
"""
from alembic import op
import sqlalchemy as sa

revision = "512cacd33439"
down_revision = "b91d7e2a4c10"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    existing_columns = {
        column["name"]
        for column in inspector.get_columns("orders")
    }

    if "promotion_code" not in existing_columns:
        op.add_column(
            "orders",
            sa.Column("promotion_code", sa.String(length=50), nullable=True),
        )

    if "discount_amount" not in existing_columns:
        op.add_column(
            "orders",
            sa.Column(
                "discount_amount",
                sa.Numeric(10, 2),
                nullable=False,
                server_default=sa.text("0.00"),
            ),
        )


def downgrade():
    op.drop_column("orders", "discount_amount")
    op.drop_column("orders", "promotion_code")

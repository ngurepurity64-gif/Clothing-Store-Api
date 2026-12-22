
"""Add M-Pesa payments and guest order tracking

Revision ID: 6a4adc569dd8
Revises: d7e8f9a1b2c3
Create Date: 2026-12-22 13:55:07.532624
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "6a4adc569dd8"
down_revision: Union[str, Sequence[str], None] = "d7e8f9a1b2c3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "mpesa_payments",
        sa.Column(
            "payment_id",
            sa.Integer(),
            sa.Identity(always=True),
            nullable=False
        ),
        sa.Column("order_id", sa.Integer(), nullable=False),
        sa.Column("merchant_request_id", sa.String(100), nullable=True),
        sa.Column("checkout_request_id", sa.String(100), nullable=True),
        sa.Column("phone_number", sa.String(20), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "status",
            sa.String(20),
            server_default="Initiated",
            nullable=False
        ),
        sa.Column("result_code", sa.String(20), nullable=True),
        sa.Column("result_description", sa.String(500), nullable=True),
        sa.Column("mpesa_receipt_number", sa.String(50), nullable=True),
        sa.Column("transaction_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("callback_received_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["order_id"],
            ["orders.order_id"]
        ),
        sa.PrimaryKeyConstraint("payment_id"),
        sa.UniqueConstraint(
            "checkout_request_id",
            name="uq_mpesa_payments_checkout_request_id"
        )
    )

    op.add_column(
        "orders",
        sa.Column(
            "guest_tracking_token_hash",
            sa.String(64),
            nullable=True
        )
    )

    op.create_unique_constraint(
        "uq_orders_guest_tracking_token_hash",
        "orders",
        ["guest_tracking_token_hash"]
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_orders_guest_tracking_token_hash",
        "orders",
        type_="unique"
    )

    op.drop_column(
        "orders",
        "guest_tracking_token_hash"
    )

    op.drop_table("mpesa_payments")

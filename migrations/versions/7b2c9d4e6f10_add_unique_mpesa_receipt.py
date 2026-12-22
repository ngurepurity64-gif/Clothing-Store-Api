
"""Add unique constraint for M-Pesa receipts."""

from typing import Sequence, Union

from alembic import op


revision: str = "7b2c9d4e6f10"
down_revision: Union[str, Sequence[str], None] = "6a4adc569dd8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_mpesa_payments_receipt_number",
        "mpesa_payments",
        ["mpesa_receipt_number"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_mpesa_payments_receipt_number",
        "mpesa_payments",
        type_="unique",
    )

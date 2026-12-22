
"""Add department to clothes.

Revision ID: c5b5e2c6346e
Revises: 5c01b6ec3b9d
"""
from alembic import op
import sqlalchemy as sa

revision = "c5b5e2c6346e"
down_revision = "5c01b6ec3b9d"
branch_labels = None
depends_on = None

def upgrade():
    inspector = sa.inspect(op.get_bind())
    columns = {
        column["name"]
        for column in inspector.get_columns("clothes")
    }

    if "department" not in columns:
        op.add_column(
            "clothes",
            sa.Column("department", sa.String(length=50), nullable=True),
        )

def downgrade():
    # Intentionally preserve department data.
    pass
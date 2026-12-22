
"""Add inventory movement history.

Revision ID: 5f14435d1b50
Revises: 512cacd33439
"""
from alembic import op
import sqlalchemy as sa

revision = "5f14435d1b50"
down_revision = "512cacd33439"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())

    if "inventory_movements" not in inspector.get_table_names():
        op.create_table(
            "inventory_movements",
            sa.Column(
                "movement_id",
                sa.Integer(),
                sa.Identity(always=True),
                nullable=False,
            ),
            sa.Column("clothing_id", sa.Integer(), nullable=False),
            sa.Column("order_id", sa.Integer(), nullable=True),
            sa.Column("actor_user_id", sa.Integer(), nullable=True),
            sa.Column("quantity_before", sa.Integer(), nullable=False),
            sa.Column("quantity_change", sa.Integer(), nullable=False),
            sa.Column("quantity_after", sa.Integer(), nullable=False),
            sa.Column("reason", sa.String(length=30), nullable=False),
            sa.Column("notes", sa.String(length=500), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
            ),
            sa.ForeignKeyConstraint(
                ["actor_user_id"], ["users.id"]
            ),
            sa.ForeignKeyConstraint(
                ["clothing_id"], ["clothes.clothing_id"]
            ),
            sa.ForeignKeyConstraint(
                ["order_id"], ["orders.order_id"]
            ),
            sa.PrimaryKeyConstraint("movement_id"),
        )


def downgrade():
    op.drop_table("inventory_movements")

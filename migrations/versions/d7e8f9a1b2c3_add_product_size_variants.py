
"""Add selectable product sizes and variant stock.

Revision ID: d7e8f9a1b2c3
Revises: c5b5e2c6346e
"""

from alembic import op
import sqlalchemy as sa

revision = "d7e8f9a1b2c3"
down_revision = "c5b5e2c6346e"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    # Create product variants table without changing existing products.
    if "clothing_variants" not in inspector.get_table_names():
        op.create_table(
            "clothing_variants",
            sa.Column(
                "variant_id",
                sa.Integer(),
                sa.Identity(always=True),
                primary_key=True,
            ),
            sa.Column(
                "clothing_id",
                sa.Integer(),
                sa.ForeignKey("clothes.clothing_id"),
                nullable=False,
            ),
            sa.Column("size", sa.String(50), nullable=False),
            sa.Column(
                "quantity",
                sa.Integer(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "is_active",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
            sa.UniqueConstraint(
                "clothing_id",
                "size",
                name="uq_clothing_variant_size",
            ),
        )

    # Add optional variant references to order items.
    inspector = sa.inspect(bind)
    order_item_columns = {
        column["name"]
        for column in inspector.get_columns("order_items")
    }

    if "variant_id" not in order_item_columns:
        op.add_column(
            "order_items",
            sa.Column(
                "variant_id",
                sa.Integer(),
                sa.ForeignKey("clothing_variants.variant_id"),
                nullable=True,
            ),
        )

    if "selected_size" not in order_item_columns:
        op.add_column(
            "order_items",
            sa.Column(
                "selected_size",
                sa.String(50),
                nullable=True,
            ),
        )

    # Add optional variant references to inventory history.
    inspector = sa.inspect(bind)
    movement_columns = {
        column["name"]
        for column in inspector.get_columns("inventory_movements")
    }

    if "variant_id" not in movement_columns:
        op.add_column(
            "inventory_movements",
            sa.Column(
                "variant_id",
                sa.Integer(),
                sa.ForeignKey("clothing_variants.variant_id"),
                nullable=True,
            ),
        )

    if "size" not in movement_columns:
        op.add_column(
            "inventory_movements",
            sa.Column("size", sa.String(50), nullable=True),
        )


def downgrade():
    # Intentionally preserve variant and order history data.
    pass

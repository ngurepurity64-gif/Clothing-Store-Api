
"""Add store engagement and management features.

Revision ID: b91d7e2a4c10
Revises: a83b218aa080
"""
from alembic import op
import sqlalchemy as sa

revision = "b91d7e2a4c10"
down_revision = "a83b218aa080"
branch_labels = None
depends_on = None


def _table_exists(name):
    return name in sa.inspect(op.get_bind()).get_table_names()


def _index_exists(table_name, index_name):
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table(table_name):
        return False
    return any(
        index["name"] == index_name
        for index in inspector.get_indexes(table_name)
    )


def upgrade():
    # Create only tables that do not already exist.
    if not _table_exists("wishlist_items"):
        op.create_table(
            "wishlist_items",
            sa.Column(
                "wishlist_item_id",
                sa.Integer(),
                sa.Identity(always=True),
                primary_key=True,
            ),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "clothing_id",
                sa.Integer(),
                sa.ForeignKey("clothes.clothing_id", ondelete="CASCADE"),
                nullable=False,
            ),
        )

    if not _table_exists("product_reviews"):
        op.create_table(
            "product_reviews",
            sa.Column(
                "review_id",
                sa.Integer(),
                sa.Identity(always=True),
                primary_key=True,
            ),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "clothing_id",
                sa.Integer(),
                sa.ForeignKey("clothes.clothing_id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("rating", sa.Integer(), nullable=False),
            sa.Column("title", sa.String(120)),
            sa.Column("comment", sa.String(1000)),
            sa.Column("is_approved", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )

    if not _table_exists("promotions"):
        op.create_table(
            "promotions",
            sa.Column(
                "promotion_id",
                sa.Integer(),
                sa.Identity(always=True),
                primary_key=True,
            ),
            sa.Column("code", sa.String(40), nullable=False, unique=True),
            sa.Column("description", sa.String(255)),
            sa.Column("discount_percent", sa.Integer(), nullable=False),
            sa.Column("is_active", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("starts_at", sa.DateTime(timezone=True)),
            sa.Column("ends_at", sa.DateTime(timezone=True)),
        )

    if not _table_exists("newsletter_subscribers"):
        op.create_table(
            "newsletter_subscribers",
            sa.Column(
                "subscriber_id",
                sa.Integer(),
                sa.Identity(always=True),
                primary_key=True,
            ),
            sa.Column("email", sa.String(255), nullable=False, unique=True),
            sa.Column("is_active", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("subscribed_at", sa.DateTime(timezone=True), nullable=False),
        )

    # Create missing indexes without duplicating existing ones.
    indexes = [
        ("wishlist_items", "ix_wishlist_items_user_id", ["user_id"]),
        ("wishlist_items", "ix_wishlist_items_clothing_id", ["clothing_id"]),
        ("product_reviews", "ix_product_reviews_user_id", ["user_id"]),
        ("product_reviews", "ix_product_reviews_clothing_id", ["clothing_id"]),
        ("promotions", "ix_promotions_code", ["code"]),
        ("newsletter_subscribers", "ix_newsletter_subscribers_email", ["email"]),
    ]

    for table_name, index_name, columns in indexes:
        if not _index_exists(table_name, index_name):
            op.create_index(index_name, table_name, columns)


def downgrade():
    op.drop_index("ix_newsletter_subscribers_email", table_name="newsletter_subscribers")
    op.drop_table("newsletter_subscribers")
    op.drop_index("ix_promotions_code", table_name="promotions")
    op.drop_table("promotions")
    op.drop_index("ix_product_reviews_clothing_id", table_name="product_reviews")
    op.drop_index("ix_product_reviews_user_id", table_name="product_reviews")
    op.drop_table("product_reviews")
    op.drop_index("ix_wishlist_items_clothing_id", table_name="wishlist_items")
    op.drop_index("ix_wishlist_items_user_id", table_name="wishlist_items")
    op.drop_table("wishlist_items")

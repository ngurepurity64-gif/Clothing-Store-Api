"""add inventory movement history

Revision ID: 5f14435d1b50
Revises: 512cacd33439
Create Date: 2026-12-21 08:45:27.832468

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5f14435d1b50'
down_revision: Union[str, Sequence[str], None] = '512cacd33439'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create inventory movement history."""
    op.create_table(
        'inventory_movements',
        sa.Column(
            'movement_id',
            sa.Integer(),
            sa.Identity(always=True),
            nullable=False
        ),
        sa.Column('clothing_id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=True),
        sa.Column('actor_user_id', sa.Integer(), nullable=True),
        sa.Column('quantity_before', sa.Integer(), nullable=False),
        sa.Column('quantity_change', sa.Integer(), nullable=False),
        sa.Column('quantity_after', sa.Integer(), nullable=False),
        sa.Column('reason', sa.String(length=30), nullable=False),
        sa.Column('notes', sa.String(length=500), nullable=True),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            nullable=False
        ),
        sa.ForeignKeyConstraint(['actor_user_id'], ['users.id']),
        sa.ForeignKeyConstraint(
            ['clothing_id'],
            ['clothes.clothing_id']
        ),
        sa.ForeignKeyConstraint(['order_id'], ['orders.order_id']),
        sa.PrimaryKeyConstraint('movement_id')
    )


def downgrade() -> None:
    """Remove inventory movement history."""
    op.drop_table('inventory_movements')
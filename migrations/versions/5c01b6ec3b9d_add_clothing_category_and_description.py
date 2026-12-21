"""add clothing category and description"""

from alembic import op
import sqlalchemy as sa

revision = '5c01b6ec3b9d'
down_revision = '5f14435d1b50'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'clothes',
        sa.Column('category', sa.String(length=100), nullable=True)
    )
    op.add_column(
        'clothes',
        sa.Column('description', sa.String(length=1000), nullable=True)
    )
    op.alter_column(
        'clothes', 'name',
        existing_type=sa.VARCHAR(length=50),
        type_=sa.String(length=100),
        existing_nullable=False
    )
    op.alter_column(
        'clothes', 'brand',
        existing_type=sa.VARCHAR(length=50),
        type_=sa.String(length=100),
        existing_nullable=True
    )
    op.alter_column(
        'clothes', 'color',
        existing_type=sa.VARCHAR(length=30),
        type_=sa.String(length=50),
        existing_nullable=True
    )
    op.alter_column(
        'clothes', 'size',
        existing_type=sa.VARCHAR(length=10),
        type_=sa.String(length=100),
        existing_nullable=True
    )


def downgrade() -> None:
    op.alter_column(
        'clothes', 'size',
        existing_type=sa.String(length=100),
        type_=sa.VARCHAR(length=10),
        existing_nullable=True
    )
    op.alter_column(
        'clothes', 'color',
        existing_type=sa.String(length=50),
        type_=sa.VARCHAR(length=30),
        existing_nullable=True
    )
    op.alter_column(
        'clothes', 'brand',
        existing_type=sa.String(length=100),
        type_=sa.VARCHAR(length=50),
        existing_nullable=True
    )
    op.alter_column(
        'clothes', 'name',
        existing_type=sa.String(length=100),
        type_=sa.VARCHAR(length=50),
        existing_nullable=False
    )
    op.drop_column('clothes', 'description')
    op.drop_column('clothes', 'category')
"""add_missing_user_fields

Revision ID: 7fed0cbb7c07
Revises: 20250318000001
Create Date: 2026-03-19 06:52:14.937641

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7fed0cbb7c07'
down_revision = '20250318000001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing columns to users table
    op.add_column('users', sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'))
    op.add_column('users', sa.Column('avatar_path', sa.String(length=500), nullable=True))
    op.add_column('users', sa.Column('bio', sa.Text(), nullable=True))


def downgrade() -> None:
    # Remove columns if downgrading
    op.drop_column('users', 'bio')
    op.drop_column('users', 'avatar_path')
    op.drop_column('users', 'is_active')

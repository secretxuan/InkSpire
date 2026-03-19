"""add_user_reset_fields

Revision ID: c976fe110fde
Revises: 0ba2bc41b748
Create Date: 2026-03-19 10:14:15.678901

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c976fe110fde'
down_revision = '0ba2bc41b748'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing reset_token and reset_token_expires columns to users table
    op.add_column('users', sa.Column('reset_token', sa.String(length=255), nullable=True))
    op.create_index('ix_users_reset_token', 'users', ['reset_token'])
    op.add_column('users', sa.Column('reset_token_expires', sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    # Remove columns if downgrading
    op.drop_index('ix_users_reset_token', table_name='users')
    op.drop_column('users', 'reset_token_expires')
    op.drop_column('users', 'reset_token')

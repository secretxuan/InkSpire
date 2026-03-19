"""add_missing_novel_fields

Revision ID: 71acd16b1ab5
Revises: 7fed0cbb7c07
Create Date: 2026-03-19 07:08:37.234567

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '71acd16b1ab5'
down_revision = '7fed0cbb7c07'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing cover_image_path column to novels table
    op.add_column('novels', sa.Column('cover_image_path', sa.String(length=500), nullable=True))


def downgrade() -> None:
    # Remove column if downgrading
    op.drop_column('novels', 'cover_image_path')

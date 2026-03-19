"""add_missing_chapter_fields

Revision ID: 0ba2bc41b748
Revises: 71acd16b1ab5
Create Date: 2026-03-19 09:50:12.345678

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0ba2bc41b748'
down_revision = '71acd16b1ab5'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing chapter_metadata column to chapters table
    op.add_column('chapters', sa.Column('chapter_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True))


def downgrade() -> None:
    # Remove column if downgrading
    op.drop_column('chapters', 'chapter_metadata')

"""Add language field to novels table

Revision ID: add_language_novels
Revises: c976fe110fde
Create Date: 2026-03-19 18:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_language_novels'
down_revision = 'c976fe110fde'
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {col["name"] for col in inspector.get_columns("novels")}

    # Add language column only when it does not already exist.
    if "language" not in columns:
        op.add_column('novels',
                      sa.Column('language', sa.String(10), nullable=False, server_default='en')
                      )

    # Update existing novels based on genre or content
    # Chinese genres should be marked as Chinese
    op.execute("""
        UPDATE novels
        SET language = 'zh'
        WHERE genre IN ('wuxia', 'xianxia', 'xuanhuan', 'shuangwen', 'dushi', 'lishi')
           OR original_idea ~ '[\u4e00-\u9fff]'
    """)


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {col["name"] for col in inspector.get_columns("novels")}

    # Remove language column only when present.
    if "language" in columns:
        op.drop_column('novels', 'language')

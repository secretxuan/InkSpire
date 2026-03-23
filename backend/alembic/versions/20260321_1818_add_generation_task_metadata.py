"""add task_metadata column to generation_tasks

Revision ID: 20260321_1818
Revises: 20260320_1200
Create Date: 2026-03-21 18:18:00.000000
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20260321_1818"
down_revision = "20260320_1200"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {col["name"] for col in inspector.get_columns("generation_tasks")}

    if "task_metadata" not in columns:
        op.add_column("generation_tasks", sa.Column("task_metadata", sa.JSON(), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {col["name"] for col in inspector.get_columns("generation_tasks")}

    if "task_metadata" in columns:
        op.drop_column("generation_tasks", "task_metadata")

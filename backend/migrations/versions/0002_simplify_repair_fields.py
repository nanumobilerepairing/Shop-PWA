"""Simplify repair_jobs by removing unused intake detail columns

Revision ID: 0002_simplify_repair_fields
Revises: 0001_initial_schema
Create Date: 2026-12-10
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_simplify_repair_fields"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column("repair_jobs", "problem_description")
    op.drop_column("repair_jobs", "diagnosis")
    op.drop_column("repair_jobs", "device_condition")
    op.drop_column("repair_jobs", "accessories_received")
    op.drop_column("repair_jobs", "priority")
    op.drop_column("repair_jobs", "expected_at")
    op.drop_column("repair_jobs", "internal_notes")


def downgrade() -> None:
    op.add_column("repair_jobs", sa.Column("internal_notes", sa.Text(), nullable=True))
    op.add_column("repair_jobs", sa.Column("expected_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "repair_jobs",
        sa.Column("priority", sa.String(length=20), nullable=False, server_default="normal"),
    )
    op.add_column("repair_jobs", sa.Column("accessories_received", sa.Text(), nullable=True))
    op.add_column("repair_jobs", sa.Column("device_condition", sa.Text(), nullable=True))
    op.add_column("repair_jobs", sa.Column("diagnosis", sa.Text(), nullable=True))
    op.add_column(
        "repair_jobs",
        sa.Column("problem_description", sa.Text(), nullable=False, server_default=""),
    )

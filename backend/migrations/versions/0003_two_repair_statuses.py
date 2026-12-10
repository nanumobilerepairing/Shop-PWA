"""Simplify repair statuses to two steps (in_progress, completed)

Revision ID: 0003_two_repair_statuses
Revises: 0002_simplify_repair_fields
Create Date: 2026-12-10
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_two_repair_statuses"
down_revision: Union[str, None] = "0002_simplify_repair_fields"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        UPDATE repair_jobs
        SET status = 'in_progress'
        WHERE status IN ('received', 'pending_diagnosis', 'waiting_for_parts')
        """
    )
    op.execute(
        """
        UPDATE repair_jobs
        SET
            status = 'completed',
            completed_at = COALESCE(completed_at, delivered_at, updated_at, received_at)
        WHERE status IN ('ready_for_delivery', 'delivered', 'cancelled')
        """
    )
    op.execute(
        """
        UPDATE repair_status_history
        SET old_status = 'in_progress'
        WHERE old_status IN ('received', 'pending_diagnosis', 'waiting_for_parts')
        """
    )
    op.execute(
        """
        UPDATE repair_status_history
        SET old_status = 'completed'
        WHERE old_status IN ('ready_for_delivery', 'delivered', 'cancelled')
        """
    )
    op.execute(
        """
        UPDATE repair_status_history
        SET new_status = 'in_progress'
        WHERE new_status IN ('received', 'pending_diagnosis', 'waiting_for_parts')
        """
    )
    op.execute(
        """
        UPDATE repair_status_history
        SET new_status = 'completed'
        WHERE new_status IN ('ready_for_delivery', 'delivered', 'cancelled')
        """
    )

    op.alter_column(
        "repair_jobs",
        "status",
        existing_type=sa.String(length=40),
        nullable=False,
        server_default="in_progress",
    )
    op.create_check_constraint(
        "ck_repair_jobs_status",
        "repair_jobs",
        "status IN ('in_progress', 'completed')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_repair_jobs_status", "repair_jobs", type_="check")
    op.alter_column(
        "repair_jobs",
        "status",
        existing_type=sa.String(length=40),
        nullable=False,
        server_default="received",
    )

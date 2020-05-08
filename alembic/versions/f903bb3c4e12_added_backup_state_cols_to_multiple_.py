"""added backup state cols to multiple tables

Revision ID: f903bb3c4e12
Revises: 803793682d5b
Create Date: 2019-06-11 07:49:12.048308

"""
from alembic import op
import sqlalchemy as sa
from enum import Enum

# revision identifiers, used by Alembic.
revision = 'f903bb3c4e12'
down_revision = '803793682d5b'
branch_labels = None
depends_on = None


# Exact copy of fmeter.models.BackupState
class BackupState:
    """
    Used for indicating the backup state of a given record
    """
    default = 0
    success = 1
    failed = 2


BACKUP_STATE_DEFAULT = BackupState.default
NAME = "backup_state"


def upgrade():
    # Measure
    op.add_column('measures', sa.Column(NAME, sa.INTEGER(), default=BackupState.default))
    op.execute("UPDATE measures SET backup_state = 0")
    print("Updated measures")

    # MeasureRun
    op.add_column('measure_runs', sa.Column(NAME, sa.INTEGER(), default=BackupState.default))
    op.execute("UPDATE measure_runs SET backup_state = 0")
    print("Updated measure runs")

    # MeasureResult
    op.add_column('measure_results', sa.Column(NAME, sa.INTEGER(), default=BackupState.default))
    op.execute("UPDATE measure_results SET backup_state = 0")
    print("Updated measure result")

    # Schedule
    op.add_column('schedules', sa.Column(NAME, sa.INTEGER(), default=BackupState.default))
    op.execute("UPDATE schedules SET backup_state = 0")
    print("Updated schedules")


def downgrade():
    op.drop_column('measures', 'backup_state')
    op.drop_column('measure_runs', 'backup_state')
    op.drop_column('measure_results', 'backup_state')
    op.drop_column('schedules', 'backup_state')
    print("Cols dropped")

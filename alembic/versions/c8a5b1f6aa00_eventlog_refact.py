"""eventlog-refact

Revision ID: c8a5b1f6aa00
Revises: f903bb3c4e12
Create Date: 2019-06-30 11:12:07.322810

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c8a5b1f6aa00'
down_revision = 'f903bb3c4e12'
branch_labels = None
depends_on = None


def upgrade():
    op.drop_column('event_logs', 'type_id')
    op.drop_column('event_logs', 'category_id')
    print("'event_logs' legacy cols dropped")

    # Drop legacy event types
    op.drop_table('event_log_types')
    op.drop_table('event_log_categories')

    op.add_column(
        'event_logs',
        sa.Column('type', sa.Integer, default=0)
    )


def downgrade():
    op.drop_column('event_logs', 'type')

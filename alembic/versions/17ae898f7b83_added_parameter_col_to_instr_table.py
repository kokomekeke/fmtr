"""added parameter col to instr table

Revision ID: 17ae898f7b83
Revises: 39900171819d
Create Date: 2019-07-02 17:11:14.441093

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '17ae898f7b83'
down_revision = '39900171819d'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'instruments',
        sa.Column('parameters', sa.String(length=255), default='')
    )


def downgrade():
    op.drop_column('instruments', 'parameters')

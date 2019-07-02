"""added settings table

Revision ID: 39900171819d
Revises: c8a5b1f6aa00
Create Date: 2019-07-02 10:30:22.287667

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '39900171819d'
down_revision = 'c8a5b1f6aa00'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'settings',
        sa.Column('id', sa.Integer, autoincrement=True),
        sa.Column('key', sa.Text()),
        sa.Column('value', sa.Text()),
    )


def downgrade():
    op.drop_table('settings')

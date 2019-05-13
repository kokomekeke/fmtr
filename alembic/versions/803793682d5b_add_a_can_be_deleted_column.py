"""Add a can_be_deleted column

Revision ID: 803793682d5b
Revises: 
Create Date: 2019-05-13 14:07:31.964869

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '803793682d5b'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'measures',
        sa.Column('can_be_deleted', sa.Boolean, default=False)
    )
    op.execute("""
        UPDATE measures
        SET can_be_deleted = 'FALSE'
    """)


def downgrade():
    op.drop_column('measures', 'can_be_deleted')

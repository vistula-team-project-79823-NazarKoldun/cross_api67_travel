"""add travel_projects.is_public

Revision ID: a1c4e7b20d59
Revises: ef0b6e4048f6

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a1c4e7b20d59'
down_revision: Union[str, Sequence[str], None] = 'ef0b6e4048f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Existing trips stay private until their owner publishes them.
    op.add_column(
        'travel_projects',
        sa.Column('is_public', sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column('travel_projects', 'is_public')

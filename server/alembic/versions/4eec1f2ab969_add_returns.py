"""add_returns

Revision ID: 4eec1f2ab969
Revises: ebc2348e5b7d
Create Date: 2026-12-31 12:25:28.002149

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '4eec1f2ab969'
down_revision: Union[str, Sequence[str], None] = 'ebc2348e5b7d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass

"""add policy chunks

Revision ID: ebc2348e5b7d
Revises: 713550083da2
Create Date: 2026-12-22 14:01:31.383621

"""
from typing import Sequence, Union
import pgvector.sqlalchemy
from alembic import op
import sqlalchemy as sa


revision: str = 'ebc2348e5b7d'
down_revision: Union[str, Sequence[str], None] = 'f6a364de9d07'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table('policy_chunks',
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('section', sa.String(length=200), nullable=False),
    sa.Column('content', sa.Text(), nullable=False),
    sa.Column('embedding', pgvector.sqlalchemy.vector.VECTOR(dim=384), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('policy_chunks')

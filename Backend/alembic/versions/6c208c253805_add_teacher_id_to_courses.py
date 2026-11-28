"""Add teacher_id to courses

Revision ID: 6c208c253805
Revises: a76cec1d1a7c
Create Date: 2026-11-28 13:05:58.538964

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6c208c253805'
down_revision: Union[str, Sequence[str], None] = 'a76cec1d1a7c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('courses', sa.Column('teacher_id', sa.Integer(), nullable=True))
    op.create_foreign_key(
        'fk_courses_teacher_id_users',
        'courses',
        'users',
        ['teacher_id'],
        ['id'],
        ondelete='SET NULL',
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('fk_courses_teacher_id_users', 'courses', type_='foreignkey')
    op.drop_column('courses', 'teacher_id')

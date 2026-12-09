"""decision drivers

Revision ID: e1a7c3d9f2b4
Revises: bbef744293c6
Create Date: 2026-12-09 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'e1a7c3d9f2b4'
down_revision: Union[str, Sequence[str], None] = 'bbef744293c6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "decisions",
        sa.Column("drivers", postgresql.ARRAY(sa.Text()), server_default="{}", nullable=False),
    )
    # existing single-driver rows; tables and "Car N" titles are filled by `undercut ingest-decisions`
    op.execute("UPDATE decisions SET drivers = ARRAY[driver] WHERE driver IS NOT NULL")
    op.create_index("ix_decisions_drivers", "decisions", ["drivers"], unique=False, postgresql_using="gin")


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_decisions_drivers", table_name="decisions", postgresql_using="gin")
    op.drop_column("decisions", "drivers")

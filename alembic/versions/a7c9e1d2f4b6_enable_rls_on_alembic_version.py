"""enable rls on alembic_version metadata table

Revision ID: a7c9e1d2f4b6
Revises: f2b3c4d5e6f7
Create Date: 2026-04-08 00:30:00.000000

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a7c9e1d2f4b6"
down_revision: str | Sequence[str] | None = "f2b3c4d5e6f7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""

    op.execute(
        """
        DO $$
        BEGIN
            IF to_regclass('public.alembic_version') IS NOT NULL THEN
                ALTER TABLE public.alembic_version ENABLE ROW LEVEL SECURITY;
                ALTER TABLE public.alembic_version NO FORCE ROW LEVEL SECURITY;
            END IF;
        END
        $$;
        """
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.execute(
        """
        DO $$
        BEGIN
            IF to_regclass('public.alembic_version') IS NOT NULL THEN
                ALTER TABLE public.alembic_version NO FORCE ROW LEVEL SECURITY;
                ALTER TABLE public.alembic_version DISABLE ROW LEVEL SECURITY;
            END IF;
        END
        $$;
        """
    )

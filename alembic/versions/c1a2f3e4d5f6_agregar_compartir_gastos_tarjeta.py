"""agregar compartir_gastos a tarjeta

Revision ID: c1a2f3e4d5f6
Revises: b8e9c1f1c2ab
Create Date: 2026-02-21

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c1a2f3e4d5f6"
down_revision: str | Sequence[str] | None = "b8e9c1f1c2ab"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""

    with op.batch_alter_table("tarjeta", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "compartir_gastos",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            )
        )


def downgrade() -> None:
    """Downgrade schema."""

    with op.batch_alter_table("tarjeta", schema=None) as batch_op:
        batch_op.drop_column("compartir_gastos")

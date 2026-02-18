"""recrear tablas con uuid usuario

Revision ID: b8e9c1f1c2ab
Revises: 42343a4dfb97
Create Date: 2026-02-18

"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b8e9c1f1c2ab"
down_revision: str | Sequence[str] | None = "42343a4dfb97"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""

    # Destructivo: recrea tablas para cambiar usuario.id de int a UUID y ajustar FKs.
    # Orden: dropear dependientes primero.
    op.execute("DROP TABLE IF EXISTS cuota CASCADE")
    op.execute("DROP TABLE IF EXISTS gasto CASCADE")
    op.execute("DROP TABLE IF EXISTS tarjeta CASCADE")
    op.execute("DROP TABLE IF EXISTS categoria CASCADE")
    op.execute("DROP TABLE IF EXISTS usuario CASCADE")

    op.create_table(
        "usuario",
        sa.Column("id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column(
            "nombre", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column(
            "email", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("usuario", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_usuario_email"), ["email"], unique=True)

    op.create_table(
        "categoria",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "nombre", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column("es_predefinida", sa.Boolean(), nullable=False),
        sa.Column("icono", sqlmodel.sql.sqltypes.AutoString(length=10), nullable=False),
        sa.Column("color", sqlmodel.sql.sqltypes.AutoString(length=7), nullable=False),
        sa.Column("usuario_id", postgresql.UUID(as_uuid=False), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "(es_predefinida = TRUE AND usuario_id IS NULL) OR (es_predefinida = FALSE AND usuario_id IS NOT NULL)",
            name="check_categoria_coherencia",
        ),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre", "usuario_id", name="uq_categoria_nombre_usuario"),
    )
    with op.batch_alter_table("categoria", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_categoria_usuario_id"), ["usuario_id"], unique=False
        )

    op.create_table(
        "tarjeta",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "nombre", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column(
            "banco", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("usuario_id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column("tarjeta_principal_id", sa.Integer(), nullable=True),
        sa.Column("limite", sa.Float(), nullable=True),
        sa.Column("dia_cierre", sa.Integer(), nullable=True),
        sa.Column("dia_vencimiento", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("tipo IN ('debito', 'credito')", name="check_tipo_tarjeta"),
        sa.ForeignKeyConstraint(["tarjeta_principal_id"], ["tarjeta.id"]),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("tarjeta", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_tarjeta_tarjeta_principal_id"),
            ["tarjeta_principal_id"],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f("ix_tarjeta_usuario_id"), ["usuario_id"], unique=False
        )

    op.create_table(
        "gasto",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("monto", sa.Float(), nullable=False),
        sa.Column("fecha", sa.Date(), nullable=False),
        sa.Column(
            "descripcion", sqlmodel.sql.sqltypes.AutoString(length=500), nullable=True
        ),
        sa.Column("forma_pago", sa.String(), nullable=False),
        sa.Column("cantidad_cuotas", sa.Integer(), nullable=False),
        sa.Column("usuario_id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column("categoria_id", sa.Integer(), nullable=False),
        sa.Column("tarjeta_id", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "forma_pago IN ('efectivo', 'debito', 'credito')",
            name="check_forma_pago_valida",
        ),
        sa.ForeignKeyConstraint(["tarjeta_id"], ["tarjeta.id"]),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"]),
        sa.ForeignKeyConstraint(["categoria_id"], ["categoria.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("gasto", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_gasto_tarjeta_id"), ["tarjeta_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_gasto_usuario_id"), ["usuario_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_gasto_categoria_id"), ["categoria_id"], unique=False
        )

    op.create_table(
        "cuota",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("gasto_id", sa.Integer(), nullable=False),
        sa.Column("numero_cuota", sa.Integer(), nullable=False),
        sa.Column("monto", sa.Float(), nullable=False),
        sa.Column("fecha_vencimiento", sa.Date(), nullable=False),
        sa.Column("pagada", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["gasto_id"], ["gasto.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("gasto_id", "numero_cuota", name="unique_cuota_por_gasto"),
    )
    with op.batch_alter_table("cuota", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_cuota_gasto_id"), ["gasto_id"], unique=False
        )
        batch_op.create_index(batch_op.f("ix_cuota_pagada"), ["pagada"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""

    # Destructivo: revierte a tablas con usuario.id int (estado previo).
    op.execute("DROP TABLE IF EXISTS cuota CASCADE")
    op.execute("DROP TABLE IF EXISTS gasto CASCADE")
    op.execute("DROP TABLE IF EXISTS tarjeta CASCADE")
    op.execute("DROP TABLE IF EXISTS categoria CASCADE")
    op.execute("DROP TABLE IF EXISTS usuario CASCADE")

    op.create_table(
        "usuario",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "nombre", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column(
            "email", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "password_hash",
            sqlmodel.sql.sqltypes.AutoString(length=255),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("usuario", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_usuario_email"), ["email"], unique=True)

    op.create_table(
        "categoria",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "nombre", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column("es_predefinida", sa.Boolean(), nullable=False),
        sa.Column("icono", sqlmodel.sql.sqltypes.AutoString(length=10), nullable=False),
        sa.Column("color", sqlmodel.sql.sqltypes.AutoString(length=7), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "(es_predefinida = TRUE AND usuario_id IS NULL) OR (es_predefinida = FALSE AND usuario_id IS NOT NULL)",
            name="check_categoria_coherencia",
        ),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre", "usuario_id", name="uq_categoria_nombre_usuario"),
    )
    with op.batch_alter_table("categoria", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_categoria_usuario_id"), ["usuario_id"], unique=False
        )

    op.create_table(
        "tarjeta",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "nombre", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column(
            "banco", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("tarjeta_principal_id", sa.Integer(), nullable=True),
        sa.Column("limite", sa.Float(), nullable=True),
        sa.Column("dia_cierre", sa.Integer(), nullable=True),
        sa.Column("dia_vencimiento", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("tipo IN ('debito', 'credito')", name="check_tipo_tarjeta"),
        sa.ForeignKeyConstraint(["tarjeta_principal_id"], ["tarjeta.id"]),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("tarjeta", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_tarjeta_tarjeta_principal_id"),
            ["tarjeta_principal_id"],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f("ix_tarjeta_usuario_id"), ["usuario_id"], unique=False
        )

    op.create_table(
        "gasto",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("monto", sa.Float(), nullable=False),
        sa.Column("fecha", sa.Date(), nullable=False),
        sa.Column(
            "descripcion", sqlmodel.sql.sqltypes.AutoString(length=500), nullable=True
        ),
        sa.Column("forma_pago", sa.String(), nullable=False),
        sa.Column("cantidad_cuotas", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("categoria_id", sa.Integer(), nullable=False),
        sa.Column("tarjeta_id", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "forma_pago IN ('efectivo', 'debito', 'credito')",
            name="check_forma_pago_valida",
        ),
        sa.ForeignKeyConstraint(["tarjeta_id"], ["tarjeta.id"]),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"]),
        sa.ForeignKeyConstraint(["categoria_id"], ["categoria.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("gasto", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_gasto_tarjeta_id"), ["tarjeta_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_gasto_usuario_id"), ["usuario_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_gasto_categoria_id"), ["categoria_id"], unique=False
        )

    op.create_table(
        "cuota",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("gasto_id", sa.Integer(), nullable=False),
        sa.Column("numero_cuota", sa.Integer(), nullable=False),
        sa.Column("monto", sa.Float(), nullable=False),
        sa.Column("fecha_vencimiento", sa.Date(), nullable=False),
        sa.Column("pagada", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["gasto_id"], ["gasto.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("gasto_id", "numero_cuota", name="unique_cuota_por_gasto"),
    )
    with op.batch_alter_table("cuota", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_cuota_gasto_id"), ["gasto_id"], unique=False
        )
        batch_op.create_index(batch_op.f("ix_cuota_pagada"), ["pagada"], unique=False)

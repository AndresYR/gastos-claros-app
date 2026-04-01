"""habilitar row level security y politicas

Revision ID: a1b2c3d4e5f6
Revises: 9451dd8d4da3
Create Date: 2026-04-01

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "9451dd8d4da3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Habilitar RLS y crear políticas de seguridad."""

    # ============================================
    # USUARIO
    # ============================================
    op.execute("ALTER TABLE usuario ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY "usuario_solo_propio" ON usuario
        FOR SELECT USING (auth.uid() = id)
    """)
    op.execute("""
        CREATE POLICY "usuario_actualiza_propio" ON usuario
        FOR UPDATE USING (auth.uid() = id)
    """)

    # ============================================
    # CATEGORIA
    # ============================================
    op.execute("ALTER TABLE categoria ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY "categoria_lee_predefinidas" ON categoria
        FOR SELECT USING (es_predefinida = true)
    """)
    op.execute("""
        CREATE POLICY "categoria_lee_propias" ON categoria
        FOR SELECT USING (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "categoria_inserta_propia" ON categoria
        FOR INSERT WITH CHECK (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "categoria_actualiza_propia" ON categoria
        FOR UPDATE USING (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "categoria_elimina_propia" ON categoria
        FOR DELETE USING (usuario_id = auth.uid())
    """)

    # ============================================
    # TARJETA
    # ============================================
    op.execute("ALTER TABLE tarjeta ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY "tarjeta_lee_propia" ON tarjeta
        FOR SELECT USING (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "tarjeta_inserta_propia" ON tarjeta
        FOR INSERT WITH CHECK (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "tarjeta_actualiza_propia" ON tarjeta
        FOR UPDATE USING (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "tarjeta_elimina_propia" ON tarjeta
        FOR DELETE USING (usuario_id = auth.uid())
    """)

    # ============================================
    # GASTO
    # ============================================
    op.execute("ALTER TABLE gasto ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY "gasto_lee_propio" ON gasto
        FOR SELECT USING (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "gasto_inserta_propio" ON gasto
        FOR INSERT WITH CHECK (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "gasto_actualiza_propio" ON gasto
        FOR UPDATE USING (usuario_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "gasto_elimina_propio" ON gasto
        FOR DELETE USING (usuario_id = auth.uid())
    """)

    # ============================================
    # CUOTA
    # ============================================
    op.execute("ALTER TABLE cuota ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY "cuota_lee_propia" ON cuota
        FOR SELECT USING (
            EXISTS (SELECT 1 FROM gasto WHERE gasto.id = cuota.gasto_id AND gasto.usuario_id = auth.uid())
        )
    """)
    op.execute("""
        CREATE POLICY "cuota_inserta_propia" ON cuota
        FOR INSERT WITH CHECK (
            EXISTS (SELECT 1 FROM gasto WHERE gasto.id = cuota.gasto_id AND gasto.usuario_id = auth.uid())
        )
    """)
    op.execute("""
        CREATE POLICY "cuota_actualiza_propia" ON cuota
        FOR UPDATE USING (
            EXISTS (SELECT 1 FROM gasto WHERE gasto.id = cuota.gasto_id AND gasto.usuario_id = auth.uid())
        )
    """)
    op.execute("""
        CREATE POLICY "cuota_elimina_propia" ON cuota
        FOR DELETE USING (
            EXISTS (SELECT 1 FROM gasto WHERE gasto.id = cuota.gasto_id AND gasto.usuario_id = auth.uid())
        )
    """)

    # ============================================
    # VINCULO
    # ============================================
    op.execute("ALTER TABLE vinculo ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY "vinculo_lee_propio" ON vinculo
        FOR SELECT USING (usuario_1_id = auth.uid() OR usuario_2_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "vinculo_inserta_propio" ON vinculo
        FOR INSERT WITH CHECK (usuario_1_id = auth.uid())
    """)

    # ============================================
    # INVITACION
    # ============================================
    op.execute("ALTER TABLE invitacion ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY "invitacion_lee_propia" ON invitacion
        FOR SELECT USING (emisor_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "invitacion_inserta_propia" ON invitacion
        FOR INSERT WITH CHECK (emisor_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "invitacion_actualiza_propia" ON invitacion
        FOR UPDATE USING (emisor_id = auth.uid())
    """)
    op.execute("""
        CREATE POLICY "invitacion_elimina_propia" ON invitacion
        FOR DELETE USING (emisor_id = auth.uid())
    """)


def downgrade() -> None:
    """Eliminar políticas de seguridad y deshabilitar RLS."""

    # Eliminar políticas de cada tabla
    tables_policies = {
        "invitacion": [
            "invitacion_lee_propia",
            "invitacion_inserta_propia",
            "invitacion_actualiza_propia",
            "invitacion_elimina_propia",
        ],
        "vinculo": ["vinculo_lee_propio", "vinculo_inserta_propio"],
        "cuota": [
            "cuota_lee_propia",
            "cuota_inserta_propia",
            "cuota_actualiza_propia",
            "cuota_elimina_propia",
        ],
        "gasto": [
            "gasto_lee_propio",
            "gasto_inserta_propio",
            "gasto_actualiza_propio",
            "gasto_elimina_propio",
        ],
        "tarjeta": [
            "tarjeta_lee_propia",
            "tarjeta_inserta_propia",
            "tarjeta_actualiza_propia",
            "tarjeta_elimina_propia",
        ],
        "categoria": [
            "categoria_lee_predefinidas",
            "categoria_lee_propias",
            "categoria_inserta_propia",
            "categoria_actualiza_propia",
            "categoria_elimina_propia",
        ],
        "usuario": ["usuario_solo_propio", "usuario_actualiza_propio"],
    }

    for table, policies in tables_policies.items():
        for policy in policies:
            op.execute(f'DROP POLICY IF EXISTS "{policy}" ON {table}')
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")

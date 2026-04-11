"""enable rls and policies for public tables

Revision ID: f2b3c4d5e6f7
Revises: 9451dd8d4da3
Create Date: 2026-04-08 00:00:00.000000

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f2b3c4d5e6f7"
down_revision: str | Sequence[str] | None = "9451dd8d4da3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES: tuple[str, ...] = (
    "usuario",
    "categoria",
    "tarjeta",
    "gasto",
    "cuota",
    "invitacion",
    "vinculo",
)


def _drop_all_policies(table_name: str) -> None:
    """Drop all existing policies on a table for deterministic rollout."""
    op.execute(
        f"""
        DO $$
        DECLARE
            policy_record RECORD;
        BEGIN
            FOR policy_record IN
                SELECT policyname
                FROM pg_policies
                WHERE schemaname = 'public'
                  AND tablename = '{table_name}'
            LOOP
                EXECUTE format('DROP POLICY IF EXISTS %I ON public.{table_name}', policy_record.policyname);
            END LOOP;
        END
        $$;
        """
    )


def upgrade() -> None:
    """Upgrade schema."""

    for table_name in TABLES:
        op.execute(f"ALTER TABLE public.{table_name} ENABLE ROW LEVEL SECURITY")
        # NO FORCE por ahora: el rol de backend usa conexión directa y requiere
        # validación operativa adicional para no romper flujos internos.
        op.execute(f"ALTER TABLE public.{table_name} NO FORCE ROW LEVEL SECURITY")
        _drop_all_policies(table_name)

    # usuario
    op.execute(
        """
        CREATE POLICY usuario_select_self
        ON public.usuario
        FOR SELECT
        USING (id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY usuario_update_self
        ON public.usuario
        FOR UPDATE
        USING (id = auth.uid())
        WITH CHECK (id = auth.uid())
        """
    )

    # categoria
    op.execute(
        """
        CREATE POLICY categoria_select_visible
        ON public.categoria
        FOR SELECT
        USING (es_predefinida = TRUE OR usuario_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY categoria_insert_owner
        ON public.categoria
        FOR INSERT
        WITH CHECK (usuario_id = auth.uid() AND es_predefinida = FALSE)
        """
    )
    op.execute(
        """
        CREATE POLICY categoria_update_owner
        ON public.categoria
        FOR UPDATE
        USING (usuario_id = auth.uid() AND es_predefinida = FALSE)
        WITH CHECK (usuario_id = auth.uid() AND es_predefinida = FALSE)
        """
    )
    op.execute(
        """
        CREATE POLICY categoria_delete_owner
        ON public.categoria
        FOR DELETE
        USING (usuario_id = auth.uid() AND es_predefinida = FALSE)
        """
    )

    # tarjeta
    op.execute(
        """
        CREATE POLICY tarjeta_select_owner
        ON public.tarjeta
        FOR SELECT
        USING (usuario_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY tarjeta_insert_owner
        ON public.tarjeta
        FOR INSERT
        WITH CHECK (usuario_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY tarjeta_update_owner
        ON public.tarjeta
        FOR UPDATE
        USING (usuario_id = auth.uid())
        WITH CHECK (usuario_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY tarjeta_delete_owner
        ON public.tarjeta
        FOR DELETE
        USING (usuario_id = auth.uid())
        """
    )

    # gasto
    op.execute(
        """
        CREATE POLICY gasto_select_owner_or_linked
        ON public.gasto
        FOR SELECT
        USING (
            usuario_id = auth.uid()
            OR EXISTS (
                SELECT 1
                FROM public.vinculo v
                WHERE (
                    (v.usuario_1_id = auth.uid() AND v.usuario_2_id = gasto.usuario_id)
                    OR (v.usuario_2_id = auth.uid() AND v.usuario_1_id = gasto.usuario_id)
                )
            )
        )
        """
    )
    op.execute(
        """
        CREATE POLICY gasto_insert_owner
        ON public.gasto
        FOR INSERT
        WITH CHECK (usuario_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY gasto_update_owner
        ON public.gasto
        FOR UPDATE
        USING (usuario_id = auth.uid())
        WITH CHECK (usuario_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY gasto_delete_owner
        ON public.gasto
        FOR DELETE
        USING (usuario_id = auth.uid())
        """
    )

    # cuota (hereda ownership/compartido vía gasto)
    op.execute(
        """
        CREATE POLICY cuota_select_owner_or_linked
        ON public.cuota
        FOR SELECT
        USING (
            EXISTS (
                SELECT 1
                FROM public.gasto g
                WHERE g.id = cuota.gasto_id
                  AND (
                    g.usuario_id = auth.uid()
                    OR EXISTS (
                        SELECT 1
                        FROM public.vinculo v
                        WHERE (
                            (v.usuario_1_id = auth.uid() AND v.usuario_2_id = g.usuario_id)
                            OR (v.usuario_2_id = auth.uid() AND v.usuario_1_id = g.usuario_id)
                        )
                    )
                  )
            )
        )
        """
    )
    op.execute(
        """
        CREATE POLICY cuota_insert_owner
        ON public.cuota
        FOR INSERT
        WITH CHECK (
            EXISTS (
                SELECT 1
                FROM public.gasto g
                WHERE g.id = cuota.gasto_id
                  AND g.usuario_id = auth.uid()
            )
        )
        """
    )
    op.execute(
        """
        CREATE POLICY cuota_update_owner
        ON public.cuota
        FOR UPDATE
        USING (
            EXISTS (
                SELECT 1
                FROM public.gasto g
                WHERE g.id = cuota.gasto_id
                  AND g.usuario_id = auth.uid()
            )
        )
        WITH CHECK (
            EXISTS (
                SELECT 1
                FROM public.gasto g
                WHERE g.id = cuota.gasto_id
                  AND g.usuario_id = auth.uid()
            )
        )
        """
    )
    op.execute(
        """
        CREATE POLICY cuota_delete_owner
        ON public.cuota
        FOR DELETE
        USING (
            EXISTS (
                SELECT 1
                FROM public.gasto g
                WHERE g.id = cuota.gasto_id
                  AND g.usuario_id = auth.uid()
            )
        )
        """
    )

    # invitacion (emisor y receptor por email)
    op.execute(
        """
        CREATE POLICY invitacion_select_sender_or_recipient
        ON public.invitacion
        FOR SELECT
        USING (
            emisor_id = auth.uid()
            OR lower(email_destino) = lower(
                COALESCE(
                    (SELECT u.email FROM public.usuario u WHERE u.id = auth.uid()),
                    ''
                )
            )
        )
        """
    )
    op.execute(
        """
        CREATE POLICY invitacion_insert_sender
        ON public.invitacion
        FOR INSERT
        WITH CHECK (emisor_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY invitacion_update_sender
        ON public.invitacion
        FOR UPDATE
        USING (emisor_id = auth.uid())
        WITH CHECK (emisor_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY invitacion_delete_sender
        ON public.invitacion
        FOR DELETE
        USING (emisor_id = auth.uid())
        """
    )

    # vinculo
    op.execute(
        """
        CREATE POLICY vinculo_select_participant
        ON public.vinculo
        FOR SELECT
        USING (usuario_1_id = auth.uid() OR usuario_2_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY vinculo_insert_participant
        ON public.vinculo
        FOR INSERT
        WITH CHECK (usuario_1_id = auth.uid() OR usuario_2_id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY vinculo_delete_participant
        ON public.vinculo
        FOR DELETE
        USING (usuario_1_id = auth.uid() OR usuario_2_id = auth.uid())
        """
    )


def downgrade() -> None:
    """Downgrade schema."""

    for table_name in TABLES:
        _drop_all_policies(table_name)
        op.execute(f"ALTER TABLE public.{table_name} DISABLE ROW LEVEL SECURITY")

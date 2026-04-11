from __future__ import annotations
from datetime import date
from typing import Any
import reflex as rx
from sqlmodel import or_, select

from registro_gastos.models.categoria import Categoria
from registro_gastos.models.cuota import Cuota
from registro_gastos.models.gasto import Gasto
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.seed import seed_categorias
from registro_gastos.state.auth_state import AuthState
from .gasto_filter_state import GastoFilterState


class GastoState(rx.State):
    """Estado orquestador para la visualización y carga de gastos."""

    gastos: list[Gasto] = []
    tarjetas: list[Tarjeta] = []
    tarjetas_options: list[str] = []
    categorias: list[Categoria] = []
    categorias_options: list[str] = []
    categorias_filtro_options: list[str] = ["0|Todas las categorías"]

    tarjeta_id: str = ""  # ID de tarjeta seleccionada en la vista de tarjetas
    tarjeta_es_titular: bool = False
    cuotas_resumen: dict[str, str] = {}

    error: str = ""
    success: str = ""
    is_loading_gastos: bool = False
    is_loading_recientes: bool = False

    def _clear_messages(self) -> None:
        self.error = ""
        self.success = ""

    async def load_page_data(self) -> Any:
        """Carga inicial consolidada de la página de gastos."""
        return [
            GastoState.load_tarjetas,
            GastoState.load_categorias,
            GastoState.load_gastos,
        ]

    async def load_categorias(self) -> Any:
        # El seed solo debería correr si no hay categorías predefinidas
        # Por ahora lo dejamos pero con una comprobación mínima en seed.py
        seed_categorias()

        auth = await self.get_state(AuthState)
        if not auth.user_id:
            return rx.redirect("/login")

        with rx.session() as session:
            self.categorias = list(
                session.exec(
                    select(Categoria)
                    .where(
                        or_(
                            Categoria.es_predefinida == True,
                            Categoria.usuario_id == auth.user_id,
                        )
                    )
                    .order_by(Categoria.es_predefinida.desc(), Categoria.nombre.asc())
                ).all()
            )

        self.categorias_options = [
            f"{c.id}|{c.icono} {c.nombre}" for c in self.categorias
        ]
        self.categorias_filtro_options = [
            "0|Todas las categorías"
        ] + self.categorias_options
        return None

    async def load_tarjetas(self) -> Any:
        auth = await self.get_state(AuthState)
        if not auth.user_id:
            return rx.redirect("/login")

        with rx.session() as session:
            self.tarjetas = list(
                session.exec(
                    select(Tarjeta)
                    .where(Tarjeta.usuario_id == auth.user_id)
                    .order_by(Tarjeta.created_at.desc())
                ).all()
            )
        self.tarjetas_options = [str(t.id) for t in self.tarjetas]
        return None

    async def load_recientes(self) -> Any:
        """Carga los últimos 5 gastos para el dashboard."""
        self._clear_messages()
        self.is_loading_recientes = True
        auth = await self.get_state(AuthState)
        if not auth.user_id:
            self.is_loading_recientes = False
            return rx.redirect("/login")

        try:
            with rx.session() as session:
                self.gastos = list(
                    session.exec(
                        select(Gasto)
                        .where(Gasto.usuario_id == auth.user_id)
                        .order_by(Gasto.fecha.desc(), Gasto.created_at.desc())
                        .limit(5)
                    ).all()
                )
        finally:
            self.is_loading_recientes = False
        return None

    async def load_gastos(self) -> Any:
        self._clear_messages()
        self.is_loading_gastos = True
        auth = await self.get_state(AuthState)
        if not auth.user_id:
            self.is_loading_gastos = False
            return rx.redirect("/login")

        filter_state = await self.get_state(GastoFilterState)
        tarjeta_id_str = (self.tarjeta_id or "").strip()

        try:
            with rx.session() as session:
                if not tarjeta_id_str:
                    query = select(Gasto).where(Gasto.usuario_id == auth.user_id)
                    self.tarjeta_es_titular = False
                else:
                    try:
                        query = self._query_gastos_con_permisos(
                            auth.user_id, int(tarjeta_id_str)
                        )
                    except ValueError:
                        self.error, self.tarjeta_es_titular, self.gastos = (
                            "Tarjeta inválida",
                            False,
                            [],
                        )
                        return None

                # Aplicar filtros desde GastoFilterState
                if (
                    filter_state.categoria_id_filtro
                    and not filter_state.categoria_id_filtro.startswith("0|")
                ):
                    cat_id = int(filter_state.categoria_id_filtro.split("|")[0])
                    query = query.where(Gasto.categoria_id == cat_id)

                if filter_state.forma_pago_filtro != "todas":
                    query = query.where(
                        Gasto.forma_pago == filter_state.forma_pago_filtro
                    )

                if filter_state.fecha_inicio_filtro:
                    query = query.where(
                        Gasto.fecha
                        >= date.fromisoformat(filter_state.fecha_inicio_filtro)
                    )

                if filter_state.fecha_fin_filtro:
                    query = query.where(
                        Gasto.fecha <= date.fromisoformat(filter_state.fecha_fin_filtro)
                    )

                if filter_state.monto_min_filtro:
                    query = query.where(
                        Gasto.monto
                        >= float(filter_state.monto_min_filtro.replace(",", "."))
                    )

                if filter_state.monto_max_filtro:
                    query = query.where(
                        Gasto.monto
                        <= float(filter_state.monto_max_filtro.replace(",", "."))
                    )

                self.gastos = list(
                    session.exec(
                        query.order_by(Gasto.fecha.desc(), Gasto.created_at.desc())
                    ).all()
                )
                self._cargar_resumen_cuotas(session)
        finally:
            self.is_loading_gastos = False

        return None

    def _cargar_resumen_cuotas(self, session: Any):
        gasto_ids = [g.id for g in self.gastos]
        resumen: dict[str, str] = {}
        if not gasto_ids:
            self.cuotas_resumen = resumen
            return

        cuotas = list(
            session.exec(select(Cuota).where(Cuota.gasto_id.in_(gasto_ids))).all()
        )
        cuotas_por_gasto: dict[int, list[Cuota]] = {}
        for c in cuotas:
            cuotas_por_gasto.setdefault(c.gasto_id, []).append(c)

        for g in self.gastos:
            items = cuotas_por_gasto.get(g.id, [])
            if len(items) > 1:
                pagadas = sum(1 for c in items if c.pagada)
                monto = items[0].monto
                resumen[str(g.id)] = f"{pagadas}/{len(items)} | ${monto:.2f}"
            else:
                resumen[str(g.id)] = ""
        self.cuotas_resumen = resumen

    def _puede_editar_gasto(self, user_id: str, gasto: Gasto) -> bool:
        if gasto.usuario_id == user_id:
            return True
        if gasto.tarjeta_id is None:
            return False
        with rx.session() as session:
            tarjeta = session.get(Tarjeta, gasto.tarjeta_id)
            return (
                tarjeta
                and tarjeta.tarjeta_principal_id is None
                and tarjeta.usuario_id == user_id
            )

    def _query_gastos_con_permisos(self, user_id: str, tarjeta_id: int) -> Any:
        with rx.session() as session:
            tarjeta = session.get(Tarjeta, tarjeta_id)
            if not tarjeta:
                self.tarjeta_es_titular = False
                return select(Gasto).where(False)

            if tarjeta.tarjeta_principal_id is None:
                if tarjeta.usuario_id != user_id:
                    self.tarjeta_es_titular = False
                    return select(Gasto).where(False)
                self.tarjeta_es_titular = True
                extensiones = select(Tarjeta.id).where(
                    Tarjeta.tarjeta_principal_id == tarjeta_id
                )
                return select(Gasto).where(
                    or_(
                        Gasto.tarjeta_id == tarjeta_id,
                        Gasto.tarjeta_id.in_(extensiones),
                    )
                )

            self.tarjeta_es_titular = False
            if tarjeta.usuario_id != user_id:
                return select(Gasto).where(False)

            principal = session.get(Tarjeta, tarjeta.tarjeta_principal_id)
            if principal and principal.compartir_gastos:
                return select(Gasto).where(
                    or_(
                        Gasto.tarjeta_id == tarjeta_id, Gasto.tarjeta_id == principal.id
                    )
                )

            return select(Gasto).where(Gasto.tarjeta_id == tarjeta_id)

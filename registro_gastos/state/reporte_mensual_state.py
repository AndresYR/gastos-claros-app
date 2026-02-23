from __future__ import annotations

from datetime import date
from typing import Any

import reflex as rx
from pydantic import Field
from sqlalchemy import func
from sqlmodel import select

from registro_gastos.models.categoria import Categoria
from registro_gastos.models.gasto import Gasto
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.state.auth_state import AuthState


class ReporteMensualState(rx.State):
    anio: str = ""
    mes: str = ""

    total_mes: str = "0.00"

    por_categoria: list[dict[str, str]] = Field(default_factory=list)
    por_forma_pago: list[dict[str, str]] = Field(default_factory=list)
    por_tarjeta: list[dict[str, str]] = Field(default_factory=list)

    error: str = ""

    def set_anio(self, value: str) -> None:
        self.anio = value

    def set_mes(self, value: str) -> None:
        self.mes = value

    def _clear_error(self) -> None:
        self.error = ""

    def _parse_int(self, value: str) -> int:
        return int((value or "").strip())

    def _month_range(self, year: int, month: int) -> tuple[date, date]:
        start = date(year, month, 1)
        end = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
        return start, end

    async def init_defaults(self) -> Any:
        today = date.today()
        if not self.anio:
            self.anio = str(today.year)
        if not self.mes:
            self.mes = str(today.month)
        return await self.load_reporte()

    async def load_reporte(self) -> Any:
        self._clear_error()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        try:
            year = self._parse_int(self.anio)
            month = self._parse_int(self.mes)
        except ValueError:
            self.error = "Mes/año inválido"
            return rx.noop()

        if not (1 <= month <= 12):
            self.error = "Mes inválido"
            return rx.noop()

        start, end = self._month_range(year, month)

        with rx.session() as session:
            total = session.exec(
                select(func.coalesce(func.sum(Gasto.monto), 0.0)).where(
                    (Gasto.usuario_id == user_id)
                    & (Gasto.fecha >= start)
                    & (Gasto.fecha < end)
                )
            ).one()
            self.total_mes = f"{float(total):.2f}"

            cat_rows = session.exec(
                select(
                    Categoria.id,
                    Categoria.nombre,
                    Categoria.icono,
                    func.sum(Gasto.monto).label("total"),
                )
                .join(Categoria, Categoria.id == Gasto.categoria_id)
                .where(
                    (Gasto.usuario_id == user_id)
                    & (Gasto.fecha >= start)
                    & (Gasto.fecha < end)
                )
                .group_by(Categoria.id, Categoria.nombre, Categoria.icono)
                .order_by(func.sum(Gasto.monto).desc())
            ).all()
            self.por_categoria = [
                {
                    "label": f"{icono} {nombre}",
                    "total": f"{float(total_cat):.2f}",
                }
                for (_id, nombre, icono, total_cat) in cat_rows
            ]

            fp_rows = session.exec(
                select(Gasto.forma_pago, func.sum(Gasto.monto).label("total"))
                .where(
                    (Gasto.usuario_id == user_id)
                    & (Gasto.fecha >= start)
                    & (Gasto.fecha < end)
                )
                .group_by(Gasto.forma_pago)
                .order_by(func.sum(Gasto.monto).desc())
            ).all()
            self.por_forma_pago = [
                {
                    "label": str(forma_pago),
                    "total": f"{float(total_fp):.2f}",
                }
                for (forma_pago, total_fp) in fp_rows
            ]

            tarjeta_rows = session.exec(
                select(
                    Tarjeta.id,
                    Tarjeta.nombre,
                    Tarjeta.banco,
                    func.sum(Gasto.monto).label("total"),
                )
                .join(Tarjeta, Tarjeta.id == Gasto.tarjeta_id)
                .where(
                    (Gasto.usuario_id == user_id)
                    & (Gasto.tarjeta_id.is_not(None))
                    & (Gasto.fecha >= start)
                    & (Gasto.fecha < end)
                )
                .group_by(Tarjeta.id, Tarjeta.nombre, Tarjeta.banco)
                .order_by(func.sum(Gasto.monto).desc())
            ).all()
            self.por_tarjeta = [
                {
                    "label": f"{nombre} ({banco})",
                    "total": f"{float(total_t):.2f}",
                }
                for (_id, nombre, banco, total_t) in tarjeta_rows
            ]

        return None

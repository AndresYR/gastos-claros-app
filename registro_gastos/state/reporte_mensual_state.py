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

    total_gastado: str = "0.00"
    cantidad_gastos: int = 0

    # Cambiamos a lista de tuplas para facilitar el acceso en el frontend (item[0], item[1])
    por_categoria: list[list[str]] = Field(default_factory=list)
    por_forma_pago: list[list[str]] = Field(default_factory=list)
    por_tarjeta: list[list[str]] = Field(default_factory=list)

    error: str = ""

    @rx.var(cache=True)
    def periodo_label(self) -> str:
        if not self.mes or not self.anio:
            return ""
        meses = [
            "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
            "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
        ]
        try:
            m = int(self.mes) - 1
            return f"{meses[m]} {self.anio}"
        except:
            return ""

    def _clear_error(self) -> None:
        self.error = ""

    def _parse_int(self, value: str) -> int:
        return int((value or "").strip())

    def _month_range(self, year: int, month: int) -> tuple[date, date]:
        start = date(year, month, 1)
        if month == 12:
            end = date(year + 1, 1, 1)
        else:
            end = date(year, month + 1, 1)
        return start, end

    async def prev_month(self):
        m = int(self.mes)
        a = int(self.anio)
        if m == 1:
            self.mes = "12"
            self.anio = str(a - 1)
        else:
            self.mes = str(m - 1)
        return await self.cargar_reporte()

    async def next_month(self):
        m = int(self.mes)
        a = int(self.anio)
        if m == 12:
            self.mes = "1"
            self.anio = str(a + 1)
        else:
            self.mes = str(m + 1)
        return await self.cargar_reporte()

    async def cargar_reporte(self) -> Any:
        """Alias para cargar el reporte inicializando valores si es necesario."""
        today = date.today()
        if not self.anio:
            self.anio = str(today.year)
        if not self.mes:
            self.mes = str(today.month)
        
        return await self.load_data()

    async def load_data(self) -> Any:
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

        start, end = self._month_range(year, month)

        with rx.session() as session:
            # Total y Cantidad
            stats = session.exec(
                select(
                    func.coalesce(func.sum(Gasto.monto), 0.0),
                    func.count(Gasto.id)
                ).where(
                    (Gasto.usuario_id == user_id)
                    & (Gasto.fecha >= start)
                    & (Gasto.fecha < end)
                )
            ).one()
            
            self.total_gastado = f"{float(stats[0]):.2f}"
            self.cantidad_gastos = int(stats[1])

            # Por Categoría
            cat_rows = session.exec(
                select(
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
                .group_by(Categoria.nombre, Categoria.icono)
                .order_by(func.sum(Gasto.monto).desc())
            ).all()
            self.por_categoria = [
                [f"{icono} {nombre}", f"{float(total_cat):.2f}"]
                for (nombre, icono, total_cat) in cat_rows
            ]

            # Por Forma de Pago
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
                [str(forma_pago).capitalize(), f"{float(total_fp):.2f}"]
                for (forma_pago, total_fp) in fp_rows
            ]

            # Por Tarjeta
            tarjeta_rows = session.exec(
                select(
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
                .group_by(Tarjeta.nombre, Tarjeta.banco)
                .order_by(func.sum(Gasto.monto).desc())
            ).all()
            self.por_tarjeta = [
                [f"{nombre} ({banco})", f"{float(total_t):.2f}"]
                for (nombre, banco, total_t) in tarjeta_rows
            ]

        return None

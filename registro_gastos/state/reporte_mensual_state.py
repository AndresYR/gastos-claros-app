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
from registro_gastos.models.cuota import Cuota
from registro_gastos.state.auth_state import AuthState


class ReporteMensualState(rx.State):
    anio: str = ""
    mes: str = ""

    total_gastado: str = "0.00"
    cantidad_gastos: int = 0

    # Cuotas - Resumen de cuotas
    cuotas_pagadas_mes: int = 0
    cuotas_pendientes: int = 0

    @rx.var
    def cuotas_pagadas_mes_str(self) -> str:
        return str(self.cuotas_pagadas_mes)

    @rx.var
    def cuotas_pendientes_str(self) -> str:
        return str(self.cuotas_pendientes)

    # Cambiamos a lista de tuplas para facilitar el acceso en el frontend (item[0], item[1])
    por_categoria: list[list[str]] = []
    por_forma_pago: list[list[str]] = []
    por_tarjeta: list[list[str]] = []

    error: str = ""

    @rx.var(cache=True)
    def periodo_label(self) -> str:
        if not self.mes or not self.anio:
            return ""
        meses = [
            "Enero",
            "Febrero",
            "Marzo",
            "Abril",
            "Mayo",
            "Junio",
            "Julio",
            "Agosto",
            "Septiembre",
            "Octubre",
            "Noviembre",
            "Diciembre",
        ]
        try:
            m = int(self.mes) - 1
            return f"{meses[m]} {self.anio}"
        except:
            return ""

    @rx.var
    def categoria_segments(self) -> list[dict[str, Any]]:
        segments = []
        accumulated_percentage = 0
        total_circumference = 251.2  # 2 * PI * 40 (radius)

        for item in self.por_categoria:
            try:
                # item[2] is "XX.X%"
                percentage = float(item[2].replace("%", ""))
                if percentage <= 0:
                    continue

                segment_length = (percentage / 100) * total_circumference
                dashoffset = -(accumulated_percentage / 100) * total_circumference

                segments.append(
                    {
                        "stroke_dasharray": f"{segment_length} {total_circumference}",
                        "stroke_dashoffset": str(dashoffset),
                        "color": item[3],
                        "nombre": item[0],
                        "porcentaje": item[2],
                    }
                )
                accumulated_percentage += percentage
            except (ValueError, IndexError):
                continue

        return segments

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
                    func.coalesce(func.sum(Gasto.monto), 0.0), func.count(Gasto.id)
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
                    Categoria.color,
                    func.sum(Gasto.monto).label("total"),
                )
                .join(Categoria, Categoria.id == Gasto.categoria_id)
                .where(
                    (Gasto.usuario_id == user_id)
                    & (Gasto.fecha >= start)
                    & (Gasto.fecha < end)
                )
                .group_by(Categoria.nombre, Categoria.icono, Categoria.color)
                .order_by(func.sum(Gasto.monto).desc())
            ).all()

            total_mensual = float(stats[0])
            self.por_categoria = []
            for nombre, icono, color, total_cat in cat_rows:
                total_cat_f = float(total_cat)
                percentage = (
                    (total_cat_f / total_mensual * 100) if total_mensual > 0 else 0
                )
                self.por_categoria.append(
                    [
                        f"{icono} {nombre}",
                        f"{total_cat_f:.2f}",
                        f"{percentage:.1f}%",
                        color,
                    ]
                )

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

            # Resumen de Cuotas
            # Usar JOIN directo en lugar de subqueries para mayor confiabilidad

            # Cuotas pagadas este mes (fecha_vencimiento del mes actual está pagada)
            cuotas_pagadas = session.exec(
                select(func.count(Cuota.id))
                .join(Gasto, Gasto.id == Cuota.gasto_id)
                .where(
                    (Gasto.usuario_id == user_id)
                    & (func.extract("year", Cuota.fecha_vencimiento) == year)
                    & (func.extract("month", Cuota.fecha_vencimiento) == month)
                    & (Cuota.pagada == True)
                )
            ).one()
            self.cuotas_pagadas_mes = int(cuotas_pagadas or 0)

            # Cuotas pendientes totales (todas las cuotas futuras sin pagar)
            today = date.today()
            cuotas_pendientes = session.exec(
                select(func.count(Cuota.id))
                .join(Gasto, Gasto.id == Cuota.gasto_id)
                .where(
                    (Gasto.usuario_id == user_id)
                    & (Cuota.fecha_vencimiento >= today)
                    & (Cuota.pagada == False)
                )
            ).one()
            self.cuotas_pendientes = int(cuotas_pendientes or 0)

        return None

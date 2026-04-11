from __future__ import annotations

from datetime import date
from typing import Any

import reflex as rx
from pydantic import Field

from registro_gastos.services.critical_flow import build_monthly_report
from registro_gastos.state.auth_state import AuthState


class ReporteMensualState(rx.State):
    anio: str = ""
    mes: str = ""
    is_loading: bool = False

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
        self.is_loading = True

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            self.is_loading = False
            return rx.redirect("/login")

        try:
            year = self._parse_int(self.anio)
            month = self._parse_int(self.mes)
        except ValueError:
            self.error = "Mes/año inválido"
            self.is_loading = False
            return rx.noop()

        try:
            with rx.session() as session:
                report = build_monthly_report(session, user_id, year, month)
                self.total_gastado = report.total_gastado
                self.cantidad_gastos = report.cantidad_gastos
                self.por_categoria = report.por_categoria
                self.por_forma_pago = report.por_forma_pago
                self.por_tarjeta = report.por_tarjeta
                self.cuotas_pagadas_mes = report.cuotas_pagadas_mes
                self.cuotas_pendientes = report.cuotas_pendientes
        finally:
            self.is_loading = False

        return None

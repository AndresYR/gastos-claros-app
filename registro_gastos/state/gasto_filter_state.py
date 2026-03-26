from __future__ import annotations
from typing import Any
import reflex as rx

class GastoFilterState(rx.State):
    """Estado especializado para el filtrado de gastos."""
    
    # Filtros actuales
    categoria_id_filtro: str = "0|Todas las categorías"
    forma_pago_filtro: str = "todas"  # todas, efectivo, debito, credito
    fecha_inicio_filtro: str = ""
    fecha_fin_filtro: str = ""
    monto_min_filtro: str = ""
    monto_max_filtro: str = ""
    
    mostrar_filtros: bool = False

    def toggle_filtros(self):
        self.mostrar_filtros = not self.mostrar_filtros

    @rx.var
    def filtros_activos_count(self) -> int:
        count = 0
        if self.categoria_id_filtro and not self.categoria_id_filtro.startswith("0|"):
            count += 1
        if self.forma_pago_filtro != "todas":
            count += 1
        if self.fecha_inicio_filtro:
            count += 1
        if self.fecha_fin_filtro:
            count += 1
        if self.monto_min_filtro:
            count += 1
        if self.monto_max_filtro:
            count += 1
        return count

    def set_categoria_id_filtro(self, value: str) -> Any:
        self.categoria_id_filtro = value
        from .gasto_state import GastoState
        return GastoState.load_gastos

    def set_forma_pago_filtro(self, value: str) -> Any:
        self.forma_pago_filtro = value
        from .gasto_state import GastoState
        return GastoState.load_gastos

    def set_fecha_inicio_filtro(self, value: str) -> Any:
        self.fecha_inicio_filtro = value
        from .gasto_state import GastoState
        return GastoState.load_gastos

    def set_fecha_fin_filtro(self, value: str) -> Any:
        self.fecha_fin_filtro = value
        from .gasto_state import GastoState
        return GastoState.load_gastos

    def set_monto_min_filtro(self, value: str) -> Any:
        self.monto_min_filtro = value
        from .gasto_state import GastoState
        return GastoState.load_gastos

    def set_monto_max_filtro(self, value: str) -> Any:
        self.monto_max_filtro = value
        from .gasto_state import GastoState
        return GastoState.load_gastos

    def limpiar_filtros(self):
        self.categoria_id_filtro = "0|Todas las categorías"
        self.forma_pago_filtro = "todas"
        self.fecha_inicio_filtro = ""
        self.fecha_fin_filtro = ""
        self.monto_min_filtro = ""
        self.monto_max_filtro = ""
        from .gasto_state import GastoState
        return GastoState.load_gastos

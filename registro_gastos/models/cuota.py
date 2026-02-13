from datetime import date, datetime

import reflex as rx
import sqlalchemy
from sqlmodel import Field

from .utils import get_utc_date, get_utc_now


class Cuota(rx.Model, table=True):
    """
    Tabla de cuotas.

    Cada gasto puede generar una o más cuotas.
    - Si es pago en 1 cuota: se crea 1 registro
    - Si es en 6 cuotas: se crean 6 registros

    Las cuotas se generan automáticamente al crear un gasto.
    """

    # Relación con gasto
    gasto_id: int = Field(
        foreign_key="gasto.id",
        index=True,
        description="ID del gasto al que pertenece esta cuota",
    )

    # Datos de la cuota
    numero_cuota: int = Field(
        ge=1,  # Mayor o igual a 1
        description="Número de cuota (1, 2, 3, etc.)",
    )

    monto: float = Field(
        gt=0,  # Mayor que 0
        description="Monto de esta cuota específica",
    )

    fecha_vencimiento: date = Field(description="Fecha en que vence esta cuota")

    pagada: bool = Field(
        default=False, index=True, description="Indica si la cuota ya fue pagada"
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=sqlalchemy.DateTime(timezone=True),
        sa_column_kwargs={"server_default": sqlalchemy.func.now()},
        nullable=False,
        description="Fecha de creación del registro de cuota",
    )

    # Configuración adicional de SQLAlchemy
    __table_args__ = (
        # Una cuota única por gasto (no puede haber dos cuota #1 para el mismo gasto)
        sqlalchemy.UniqueConstraint(
            "gasto_id", "numero_cuota", name="unique_cuota_por_gasto"
        ),
    )

    def __repr__(self):
        """Representación legible de la cuota"""
        estado = "✓ pagada" if self.pagada else "✗ pendiente"
        return f"Cuota(id={self.id}, gasto_id={self.gasto_id}, #{self.numero_cuota}, ${self.monto:.2f}, {estado})"

    def marcar_como_pagada(self):
        """Marca la cuota como pagada"""
        self.pagada = True

    def marcar_como_pendiente(self):
        """Marca la cuota como pendiente (deshace el pago)"""
        self.pagada = False

    def esta_vencida(self) -> bool:
        """Verifica si la cuota está vencida y no pagada"""
        return not self.pagada and self.fecha_vencimiento < get_utc_date()

    def esta_por_vencer(self, dias: int = 7) -> bool:
        """
        Verifica si la cuota vence pronto.

        Args:
            dias: Número de días hacia adelante para considerar (default 7)

        Returns:
            True si la cuota vence en los próximos N días y no está pagada
        """
        if self.pagada:
            return False

        dias_hasta_vencimiento = (self.fecha_vencimiento - get_utc_date()).days
        return 0 <= dias_hasta_vencimiento <= dias

    def dias_hasta_vencimiento(self) -> int:
        """
        Calcula cuántos días faltan hasta el vencimiento.

        Returns:
            Número de días (positivo si es futuro, negativo si ya venció)
        """
        return (self.fecha_vencimiento - get_utc_date()).days

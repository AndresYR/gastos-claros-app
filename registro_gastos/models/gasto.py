from datetime import date, datetime
from typing import Literal

import reflex as rx
import sqlalchemy
from sqlalchemy.dialects import postgresql
from sqlmodel import Field

from .utils import get_utc_date, get_utc_now


class Gasto(rx.Model, table=True):
    """
    Tabla de gastos/compras.

    Un gasto puede ser:
    - Efectivo: tarjeta_id = None
    - Débito: tarjeta_id apunta a tarjeta tipo "debito"
    - Crédito: tarjeta_id apunta a tarjeta tipo "credito"

    Si es en cuotas (cantidad_cuotas > 1), se generan registros en tabla Cuota.
    """

    # Datos del gasto
    monto: float = Field(
        gt=0,  # Greater than (mayor que) 0
        description="Monto total de la compra (debe ser positivo)",
    )

    fecha: date = Field(
        default_factory=get_utc_date, description="Fecha en que se realizó la compra"
    )

    descripcion: str | None = Field(
        default=None,
        max_length=500,
        description="Descripción de qué se compró (opcional)",
    )

    # Forma de pago
    forma_pago: Literal["efectivo", "debito", "credito"] = Field(
        description="Forma de pago: 'efectivo', 'debito' o 'credito'",
        sa_type=sqlalchemy.String,
    )

    cantidad_cuotas: int = Field(
        default=1,
        ge=1,  # Greater or equal (mayor o igual) a 1
        description="Número de cuotas (mínimo 1)",
    )

    # Relaciones
    usuario_id: str = Field(
        foreign_key="usuario.id",
        index=True,
        description="ID del usuario que realizó el gasto",
        sa_type=postgresql.UUID(as_uuid=False),
    )

    categoria_id: int = Field(
        foreign_key="categoria.id",
        index=True,
        description="ID de la categoría del gasto (obligatorio)",
    )

    tarjeta_id: int | None = Field(
        default=None,
        foreign_key="tarjeta.id",
        index=True,
        description="ID de la tarjeta usada (None si es efectivo)",
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=sqlalchemy.DateTime(timezone=True),
        sa_column_kwargs={"server_default": sqlalchemy.func.now()},
        nullable=False,
        description="Fecha de registro del gasto en el sistema",
    )

    __table_args__ = (
        sqlalchemy.CheckConstraint(
            "forma_pago IN ('efectivo', 'debito', 'credito')",
            name="check_forma_pago_valida",
        ),
    )

    def __repr__(self):
        """Representación legible del gasto"""
        desc = f" - {self.descripcion}" if self.descripcion else ""
        cuotas = (
            f" en {self.cantidad_cuotas} cuotas" if self.cantidad_cuotas > 1 else ""
        )
        return f"Gasto(id={self.id}, monto=${self.monto:.2f}, {self.forma_pago}{cuotas}{desc})"

    def es_en_cuotas(self) -> bool:
        """Verifica si el gasto se pagó en cuotas"""
        return self.cantidad_cuotas > 1

    def monto_por_cuota(self) -> float:
        """Calcula el monto de cada cuota"""
        return self.monto / self.cantidad_cuotas

    def es_efectivo(self) -> bool:
        """Verifica si el gasto fue en efectivo"""
        return self.forma_pago == "efectivo"

    def usa_tarjeta(self) -> bool:
        """Verifica si el gasto usó tarjeta (débito o crédito)"""
        return self.tarjeta_id is not None

    def validar_coherencia(self) -> bool:
        """
        Valida que el gasto sea coherente:
        - Si es efectivo, no debe tener tarjeta_id
        - Si es débito/crédito, debe tener tarjeta_id

        Returns:
            True si es válido, False si hay inconsistencias
        """
        if self.forma_pago == "efectivo":
            return self.tarjeta_id is None
        else:  # débito o crédito
            return self.tarjeta_id is not None

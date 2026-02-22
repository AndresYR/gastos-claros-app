from datetime import datetime
from typing import Literal

import reflex as rx
import sqlalchemy
from sqlalchemy.dialects import postgresql
from sqlmodel import Field

from .utils import get_utc_now


class Tarjeta(rx.Model, table=True):
    """
    Tabla de tarjetas (débito y crédito).

    Una tarjeta puede ser:
    - Titular: tarjeta_principal_id = None
    - Extensión: tarjeta_principal_id = id de otra tarjeta

    Tipos de tarjeta:
    - "debito": No tiene límite, cierre, ni vencimiento
    - "credito": Requiere límite, cierre y vencimiento
    """

    # Campos básicos (para débito y crédito)
    nombre: str = Field(
        max_length=100,
        description="Nombre o alias de la tarjeta (ej: 'Visa Oro', 'Mastercard Débito')",
    )

    banco: str = Field(
        max_length=100, description="Banco emisor (ej: 'Santander', 'Galicia', 'BBVA')"
    )

    tipo: Literal["debito", "credito"] = Field(
        description="Tipo de tarjeta: 'debito' o 'credito'",
        sa_type=sqlalchemy.String,
    )

    # Relaciones
    usuario_id: str = Field(
        foreign_key="usuario.id",
        index=True,
        description="ID del usuario dueño de la tarjeta",
        sa_type=postgresql.UUID(as_uuid=False),
    )

    tarjeta_principal_id: int | None = Field(
        default=None,
        foreign_key="tarjeta.id",
        index=True,
        description="ID de la tarjeta principal si es extensión, None si es titular",
    )

    # Campos SOLO para tarjetas de crédito (opcionales)
    limite: float | None = Field(
        default=None,
        ge=0,  # Mayor o igual a 0
        description="Límite de crédito (solo para tipo='credito')",
    )

    dia_cierre: int | None = Field(
        default=None,
        ge=1,  # Mayor o igual a 1
        le=31,  # Menor o igual a 31
        description="Día del mes de cierre (1-31, solo para crédito)",
    )

    dia_vencimiento: int | None = Field(
        default=None,
        ge=1,
        le=31,
        description="Día del mes de vencimiento (1-31, solo para crédito)",
    )

    compartir_gastos: bool = Field(
        default=False,
        nullable=False,
        description="Si el titular comparte la visualización de gastos con extensiones",
        sa_type=sqlalchemy.Boolean,
        sa_column_kwargs={"server_default": sqlalchemy.false()},
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=sqlalchemy.DateTime(timezone=True),
        sa_column_kwargs={"server_default": sqlalchemy.func.now()},
        nullable=False,
        description="Fecha de creación de la tarjeta",
    )

    __table_args__ = (
        sqlalchemy.CheckConstraint(
            "tipo IN ('debito', 'credito')", name="check_tipo_tarjeta"
        ),
    )

    def __repr__(self):
        """Representación legible de la tarjeta"""
        extension = (
            f" (extensión de {self.tarjeta_principal_id})"
            if self.tarjeta_principal_id
            else ""
        )
        return f"Tarjeta(id={self.id}, nombre='{self.nombre}', tipo='{self.tipo}', banco='{self.banco}'{extension})"

    def es_extension(self) -> bool:
        """Verifica si la tarjeta es extensión de otra"""
        return self.tarjeta_principal_id is not None

    def es_credito(self) -> bool:
        """Verifica si es tarjeta de crédito"""
        return self.tipo == "credito"

    def es_debito(self) -> bool:
        """Verifica si es tarjeta de débito"""
        return self.tipo == "debito"

    def validar_campos_credito(self) -> bool:
        """
        Valida que si es tarjeta de crédito, tenga todos los campos requeridos.

        Returns:
            True si la validación pasa, False si falta algún campo.
        """
        if self.tipo == "credito":
            return all(
                [
                    self.limite is not None,
                    self.dia_cierre is not None,
                    self.dia_vencimiento is not None,
                ]
            )
        return True

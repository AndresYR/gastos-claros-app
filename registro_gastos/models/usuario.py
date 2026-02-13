from datetime import datetime

import reflex as rx
import sqlalchemy
from sqlmodel import Field

from .utils import get_utc_now


class Usuario(rx.Model, table=True):
    """
    Tabla de usuarios del sistema.

    Cada usuario puede tener múltiples tarjetas y gastos.
    """

    # Campos básicos
    nombre: str = Field(max_length=100, description="Nombre completo del usuario")

    email: str = Field(
        unique=True, index=True, max_length=255, description="Email único para login"
    )

    password_hash: str = Field(
        max_length=255,
        description="Contraseña hasheada con bcrypt (nunca en texto plano)",
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=sqlalchemy.DateTime(timezone=True),
        sa_column_kwargs={"server_default": sqlalchemy.func.now()},
        nullable=False,
        description="Fecha de creación del usuario",
    )

    def __repr__(self):
        """Representación legible del usuario"""
        return f"Usuario(id={self.id}, nombre='{self.nombre}', email='{self.email}')"

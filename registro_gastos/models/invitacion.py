from datetime import datetime

import reflex as rx
import sqlalchemy
from sqlalchemy.dialects import postgresql
from sqlmodel import Field

from .utils import get_utc_now


class Invitacion(rx.Model, table=True):
    """
    Representa una invitación enviada por un usuario para compartir gastos.

    Permite que un usuario invite a otro por email.
    """

    id: int | None = Field(default=None, primary_key=True)

    # El usuario que envía la invitación
    emisor_id: str = Field(
        sa_type=postgresql.UUID(as_uuid=False),
        foreign_key="usuario.id",
        nullable=False,
        index=True,
    )

    # El email de la persona invitada
    email_destino: str = Field(
        max_length=255,
        nullable=False,
        index=True,
    )

    # El estado de la invitación
    # "pendiente", "aceptado", "rechazado", "cancelado"
    estado: str = Field(
        default="pendiente",
        max_length=20,
        nullable=False,
        index=True,
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=sqlalchemy.DateTime(timezone=True),
        sa_column_kwargs={"server_default": sqlalchemy.func.now()},
        nullable=False,
    )

    updated_at: datetime | None = Field(
        default=None,
        sa_type=sqlalchemy.DateTime(timezone=True),
        nullable=True,
    )

    def __repr__(self):
        """Representación legible de la invitación"""
        return f"Invitacion(emisor_id={self.emisor_id}, email_destino='{self.email_destino}', estado='{self.estado}')"

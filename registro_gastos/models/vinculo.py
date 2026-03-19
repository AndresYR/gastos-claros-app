from datetime import datetime

import reflex as rx
import sqlalchemy
from sqlalchemy.dialects import postgresql
from sqlmodel import Field

from .utils import get_utc_now


class Vinculo(rx.Model, table=True):
    """
    Representa un vínculo de confianza entre dos usuarios para compartir gastos.

    Este vínculo es bidireccional: ambos usuarios pueden ver los gastos del otro.
    """

    id: int | None = Field(default=None, primary_key=True)

    # El usuario que inició la conexión o el primer usuario del par
    usuario_1_id: str = Field(
        sa_type=postgresql.UUID(as_uuid=False),
        foreign_key="usuario.id",
        nullable=False,
        index=True,
    )

    # El usuario que aceptó la conexión o el segundo usuario del par
    usuario_2_id: str = Field(
        sa_type=postgresql.UUID(as_uuid=False),
        foreign_key="usuario.id",
        nullable=False,
        index=True,
    )

    # Timestamp
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=sqlalchemy.DateTime(timezone=True),
        sa_column_kwargs={"server_default": sqlalchemy.func.now()},
        nullable=False,
    )

    def __repr__(self):
        """Representación legible del vínculo"""
        return f"Vinculo(usuario_1_id={self.usuario_1_id}, usuario_2_id={self.usuario_2_id})"

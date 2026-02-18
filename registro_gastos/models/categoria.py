from datetime import datetime

import reflex as rx
import sqlalchemy
from sqlalchemy.dialects import postgresql
from sqlmodel import Field

from .utils import get_utc_now


class Categoria(rx.Model, table=True):
    """
    Tabla de categorías para clasificar gastos.

    Puede ser:
    - Predefinida: disponible para todos los usuarios (es_predefinida=True, usuario_id=None)
    - Personalizada: creada por un usuario específico (es_predefinida=False, usuario_id obligatorio)
    """

    # Campos básicos
    nombre: str = Field(
        max_length=100,
        description="Nombre de la categoría (ej: 'Supermercado', 'Mascotas')",
    )

    es_predefinida: bool = Field(
        default=False,
        description="True si es categoría del sistema, False si es personalizada",
    )

    # Campos visuales
    icono: str = Field(
        max_length=10,
        description="Icono o emoji que representa la categoría (ej: '🛒', '🐕')",
    )

    color: str = Field(
        max_length=7,
        description="Color en formato hexadecimal (ej: '#4CAF50', '#FF5722')",
        sa_column_kwargs={"default": "#757575"},
    )

    # Relaciones
    usuario_id: str | None = Field(
        default=None,
        foreign_key="usuario.id",
        index=True,
        description="ID del usuario que creó la categoría (None si es predefinida)",
        sa_type=postgresql.UUID(as_uuid=False),
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=sqlalchemy.DateTime(timezone=True),
        sa_column_kwargs={"server_default": sqlalchemy.func.now()},
        nullable=False,
        description="Fecha de creación de la categoría",
    )

    __table_args__ = (
        sqlalchemy.CheckConstraint(
            "(es_predefinida = TRUE AND usuario_id IS NULL) OR (es_predefinida = FALSE AND usuario_id IS NOT NULL)",
            name="check_categoria_coherencia",
        ),
        sqlalchemy.UniqueConstraint(
            "nombre", "usuario_id", name="uq_categoria_nombre_usuario"
        ),
    )

    def __repr__(self):
        """Representación legible de la categoría"""
        tipo = "Predefinida" if self.es_predefinida else f"Usuario {self.usuario_id}"
        return f"Categoria(id={self.id}, nombre='{self.nombre}', {tipo}, icono='{self.icono}')"

    def es_predefinida_del_sistema(self) -> bool:
        """Verifica si es una categoría predefinida del sistema"""
        return self.es_predefinida

    def es_personalizada(self) -> bool:
        """Verifica si es una categoría personalizada de un usuario"""
        return not self.es_predefinida

    def puede_ser_editada(self) -> bool:
        """
        Verifica si la categoría puede ser editada.
        Solo las categorías personalizadas pueden editarse.
        """
        return self.es_personalizada()

    def puede_ser_eliminada(self) -> bool:
        """
        Verifica si la categoría puede ser eliminada.
        Solo las categorías personalizadas pueden eliminarse.
        """
        return self.es_personalizada()

    def validar_coherencia(self) -> bool:
        """
        Valida que la categoría sea coherente:
        - Si es predefinida, no debe tener usuario_id
        - Si es personalizada, debe tener usuario_id

        Returns:
            True si es válida, False si hay inconsistencias
        """
        if self.es_predefinida:
            return self.usuario_id is None
        else:
            return self.usuario_id is not None

    @classmethod
    def crear_predefinida(cls, nombre: str, icono: str, color: str = "#757575"):
        """
        Método de clase para crear una categoría predefinida del sistema.

        Args:
            nombre: Nombre de la categoría
            icono: Icono o emoji
            color: Color hexadecimal (opcional)

        Returns:
            Instancia de Categoria predefinida
        """
        return cls(
            nombre=nombre,
            es_predefinida=True,
            icono=icono,
            color=color,
            usuario_id=None,
        )

    @classmethod
    def crear_personalizada(
        cls, nombre: str, usuario_id: str, icono: str, color: str = "#757575"
    ):
        """
        Método de clase para crear una categoría personalizada.

        Args:
            nombre: Nombre de la categoría
            usuario_id: ID del usuario que la crea
            icono: Icono o emoji
            color: Color hexadecimal (opcional)

        Returns:
            Instancia de Categoria personalizada
        """
        return cls(
            nombre=nombre,
            es_predefinida=False,
            icono=icono,
            color=color,
            usuario_id=usuario_id,
        )

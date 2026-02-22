import reflex as rx
from sqlalchemy import func
from sqlmodel import select

from registro_gastos.models.categoria import Categoria


def seed_categorias() -> None:
    with rx.session() as session:
        count = session.exec(
            select(func.count()).where(Categoria.es_predefinida == True)  # noqa: E712
        ).one()

        if count == 0:
            categorias = [
                Categoria(
                    nombre="Supermercado",
                    icono="🛒",
                    color="#4CAF50",
                    es_predefinida=True,
                    usuario_id=None,
                ),
                Categoria(
                    nombre="Transporte",
                    icono="🚌",
                    color="#2196F3",
                    es_predefinida=True,
                    usuario_id=None,
                ),
                Categoria(
                    nombre="Restaurantes",
                    icono="🍽️",
                    color="#FF5722",
                    es_predefinida=True,
                    usuario_id=None,
                ),
                Categoria(
                    nombre="Salud",
                    icono="🩺",
                    color="#E91E63",
                    es_predefinida=True,
                    usuario_id=None,
                ),
                Categoria(
                    nombre="Servicios",
                    icono="💡",
                    color="#9C27B0",
                    es_predefinida=True,
                    usuario_id=None,
                ),
                Categoria(
                    nombre="Entretenimiento",
                    icono="🎬",
                    color="#FF9800",
                    es_predefinida=True,
                    usuario_id=None,
                ),
            ]
            session.add_all(categorias)
            session.commit()

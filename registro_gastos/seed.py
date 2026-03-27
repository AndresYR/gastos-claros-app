import reflex as rx
from sqlmodel import select
from registro_gastos.models.categoria import Categoria

def seed_categorias() -> None:
    """Inserta las categorías predefinidas si no existen."""
    categorias_seed = [
        {"nombre": "Supermercado", "icono": "🛒", "color": "#4CAF50"},
        {"nombre": "Farmacia", "icono": "💊", "color": "#E91E63"},
        {"nombre": "Comida", "icono": "🍔", "color": "#FF9800"},
        {"nombre": "Compras", "icono": "🛍️", "color": "#9C27B0"},
        {"nombre": "Transporte", "icono": "🚗", "color": "#2196F3"},
        {"nombre": "Hogares", "icono": "🏠", "color": "#795548"},
        {"nombre": "Servicios", "icono": "💡", "color": "#FFEB3B"},
        {"nombre": "Entretenimiento", "icono": "🎬", "color": "#607D8B"},
        {"nombre": "Ropa", "icono": "👕", "color": "#3F51B5"},
        {"nombre": "Salud", "icono": "🏥", "color": "#F44336"},
        {"nombre": "Educación", "icono": "📚", "color": "#009688"},
        {"nombre": "Combustible", "icono": "⛽", "color": "#FF5722"},
        {"nombre": "Tecnología", "icono": "📱", "color": "#00BCD4"},
        {"nombre": "Otros", "icono": "💼", "color": "#9E9E9E"},
    ]

    with rx.session() as session:
        # Traemos los nombres de las categorías predefinidas existentes
        existentes = session.exec(
            select(Categoria.nombre).where(Categoria.es_predefinida == True)
        ).all()
        nombres_existentes = set(existentes)

        nuevas = []
        for cat_data in categorias_seed:
            if cat_data["nombre"] not in nombres_existentes:
                nuevas.append(
                    Categoria(
                        nombre=cat_data["nombre"],
                        icono=cat_data["icono"],
                        color=cat_data["color"],
                        es_predefinida=True,
                        usuario_id=None,
                    )
                )
        
        if nuevas:
            session.add_all(nuevas)
            session.commit()
            print(f"Seed: Se agregaron {len(nuevas)} categorías predefinidas.")

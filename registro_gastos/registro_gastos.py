"""Welcome to Reflex! This file outlines the steps to create a basic app."""

import reflex as rx

from .models.usuario import Usuario  # noqa: F401
from .pages.categorias import categorias_page
from .pages.compartido import compartido_page
from .pages.gastos import gastos_page
from .pages.index import index_page
from .pages.login import login_page
from .pages.registro import registro_page
from .pages.reporte_mensual import reporte_mensual_page
from .pages.tarjetas import tarjetas_page
from .state.auth_state import AuthState
from .seed import seed_categorias

# Inicializar categorías predefinidas
seed_categorias()


class State(rx.State):
    """The app state."""


app = rx.App(
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap",
        "https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap",
    ],
)
app.add_page(index_page, route="/", on_load=AuthState.require_auth)
app.add_page(login_page, route="/login", on_load=AuthState.require_anon)
app.add_page(registro_page, route="/registro", on_load=AuthState.require_anon)
app.add_page(tarjetas_page, route="/tarjetas", on_load=AuthState.require_auth)
app.add_page(categorias_page, route="/categorias", on_load=AuthState.require_auth)
app.add_page(gastos_page, route="/gastos", on_load=AuthState.require_auth)
app.add_page(
    reporte_mensual_page, route="/reporte-mensual", on_load=AuthState.require_auth
)
app.add_page(compartido_page, route="/compartido", on_load=AuthState.require_auth)

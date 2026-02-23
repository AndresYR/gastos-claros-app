"""Welcome to Reflex! This file outlines the steps to create a basic app."""

import reflex as rx

from .models.usuario import Usuario  # noqa: F401
from .pages.categorias import categorias_page
from .pages.gastos import gastos_page
from .pages.index import index_page
from .pages.login import login_page
from .pages.registro import registro_page
from .pages.reporte_mensual import reporte_mensual_page
from .pages.tarjetas import tarjetas_page
from .state.auth_state import AuthState


class State(rx.State):
    """The app state."""


app = rx.App()
app.add_page(index_page, route="/", on_load=AuthState.require_auth)
app.add_page(login_page, route="/login", on_load=AuthState.require_anon)
app.add_page(registro_page, route="/registro", on_load=AuthState.require_anon)
app.add_page(tarjetas_page, route="/tarjetas", on_load=AuthState.require_auth)
app.add_page(categorias_page, route="/categorias", on_load=AuthState.require_auth)
app.add_page(gastos_page, route="/gastos", on_load=AuthState.require_auth)
app.add_page(
    reporte_mensual_page, route="/reporte-mensual", on_load=AuthState.require_auth
)

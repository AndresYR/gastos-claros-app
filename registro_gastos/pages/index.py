import reflex as rx

from registro_gastos.state.auth_state import AuthState


def index_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.hstack(
                rx.heading("Registro de Gastos", size="7"),
                rx.spacer(),
                rx.link("Tarjetas", href="/tarjetas"),
                rx.link("Categorías", href="/categorias"),
                rx.link("Gastos", href="/gastos"),
                rx.link("Reporte mensual", href="/reporte-mensual"),
                rx.button("Logout", on_click=AuthState.logout),
                width="100%",
            ),
            rx.text(f"Usuario: {AuthState.user_email}"),
            spacing="4",
            width="100%",
            padding_top="8",
        ),
        max_width="900px",
    )

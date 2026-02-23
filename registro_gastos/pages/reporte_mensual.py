import reflex as rx

from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.reporte_mensual_state import ReporteMensualState


def _row(item: dict[str, str]) -> rx.Component:
    return rx.hstack(
        rx.text(item.get("label", "")),
        rx.spacer(),
        rx.text(f"$ {item.get('total', '0.00')}"),
        width="100%",
        padding="2",
        border="1px solid #E5E7EB",
        border_radius="8px",
    )


def reporte_mensual_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.hstack(
                rx.heading("Reporte mensual", size="7"),
                rx.spacer(),
                rx.link("Inicio", href="/"),
                rx.link("Tarjetas", href="/tarjetas"),
                rx.link("Categorías", href="/categorias"),
                rx.link("Gastos", href="/gastos"),
                rx.button("Logout", on_click=AuthState.logout),
                width="100%",
                align_items="center",
            ),
            rx.cond(
                ReporteMensualState.error,
                rx.callout(
                    ReporteMensualState.error,
                    icon="triangle_alert",
                    color_scheme="red",
                ),
                rx.fragment(),
            ),
            rx.hstack(
                rx.select(
                    [str(i) for i in range(1, 13)],
                    value=ReporteMensualState.mes,
                    on_change=ReporteMensualState.set_mes,
                    placeholder="Mes",
                    width="100%",
                ),
                rx.select(
                    [str(i) for i in range(2024, 2031)],
                    value=ReporteMensualState.anio,
                    on_change=ReporteMensualState.set_anio,
                    placeholder="Año",
                    width="100%",
                ),
                rx.button(
                    "Cargar",
                    on_click=ReporteMensualState.load_reporte,
                    variant="outline",
                ),
                width="100%",
                spacing="2",
            ),
            rx.callout(
                rx.hstack(
                    rx.text("Total del mes:"),
                    rx.spacer(),
                    rx.text(f"$ {ReporteMensualState.total_mes}"),
                    width="100%",
                ),
                icon="calendar",
                color_scheme="gray",
            ),
            rx.vstack(
                rx.heading("Por categoría", size="5"),
                rx.cond(
                    ReporteMensualState.por_categoria,
                    rx.vstack(
                        rx.foreach(ReporteMensualState.por_categoria, _row),
                        width="100%",
                        spacing="2",
                    ),
                    rx.callout(
                        "Sin datos",
                        icon="info",
                        color_scheme="gray",
                    ),
                ),
                width="100%",
                spacing="2",
            ),
            rx.vstack(
                rx.heading("Por forma de pago", size="5"),
                rx.cond(
                    ReporteMensualState.por_forma_pago,
                    rx.vstack(
                        rx.foreach(ReporteMensualState.por_forma_pago, _row),
                        width="100%",
                        spacing="2",
                    ),
                    rx.callout(
                        "Sin datos",
                        icon="info",
                        color_scheme="gray",
                    ),
                ),
                width="100%",
                spacing="2",
            ),
            rx.vstack(
                rx.heading("Por tarjeta", size="5"),
                rx.cond(
                    ReporteMensualState.por_tarjeta,
                    rx.vstack(
                        rx.foreach(ReporteMensualState.por_tarjeta, _row),
                        width="100%",
                        spacing="2",
                    ),
                    rx.callout(
                        "Sin datos",
                        icon="info",
                        color_scheme="gray",
                    ),
                ),
                width="100%",
                spacing="2",
            ),
            spacing="4",
            width="100%",
            padding_top="8",
        ),
        max_width="900px",
        on_mount=ReporteMensualState.init_defaults,
    )

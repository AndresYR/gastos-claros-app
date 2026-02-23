import reflex as rx

from registro_gastos.models.gasto import Gasto
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.gasto_state import GastoState


def _gasto_row(g: Gasto) -> rx.Component:
    puede_editar = (g.usuario_id == AuthState.user_id) | GastoState.tarjeta_es_titular

    descripcion = rx.cond(g.descripcion.is_not_none(), g.descripcion, "")
    tarjeta_id = rx.cond(g.tarjeta_id.is_not_none(), g.tarjeta_id, "-")
    cuotas_resumen = GastoState.cuotas_resumen.get(str(g.id), "")

    return rx.hstack(
        rx.vstack(
            rx.hstack(
                rx.text(g.fecha),
                rx.text("-"),
                rx.text(descripcion),
                spacing="2",
            ),
            rx.hstack(
                rx.text("$"),
                rx.text(g.monto),
                rx.text("|"),
                rx.text(g.forma_pago),
                rx.cond(
                    cuotas_resumen,
                    rx.fragment(rx.text("|"), rx.text(cuotas_resumen)),
                    rx.fragment(),
                ),
                rx.text("|"),
                rx.text("Tarjeta:"),
                rx.text(tarjeta_id),
                spacing="2",
            ),
            spacing="1",
            align_items="start",
            width="100%",
        ),
        rx.spacer(),
        rx.cond(
            puede_editar,
            rx.hstack(
                rx.button(
                    "Editar",
                    on_click=lambda _: GastoState.start_edit(g.id),
                    variant="outline",
                    size="2",
                ),
                rx.button(
                    "Eliminar",
                    on_click=lambda _: GastoState.delete(g.id),
                    color_scheme="red",
                    variant="outline",
                    size="2",
                ),
                spacing="2",
            ),
            rx.badge("Solo lectura", color_scheme="gray"),
        ),
        width="100%",
        padding="3",
        border="1px solid #E5E7EB",
        border_radius="8px",
        align_items="center",
    )


def gastos_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.hstack(
                rx.heading("Gastos", size="7"),
                rx.spacer(),
                rx.link("Inicio", href="/"),
                rx.link("Tarjetas", href="/tarjetas"),
                rx.link("Categorías", href="/categorias"),
                rx.link("Reporte mensual", href="/reporte-mensual"),
                rx.button("Logout", on_click=AuthState.logout),
                width="100%",
                align_items="center",
            ),
            rx.cond(
                GastoState.error,
                rx.callout(
                    GastoState.error,
                    icon="triangle_alert",
                    color_scheme="red",
                ),
                rx.fragment(),
            ),
            rx.cond(
                GastoState.success,
                rx.callout(
                    GastoState.success,
                    icon="check",
                    color_scheme="green",
                ),
                rx.fragment(),
            ),
            rx.vstack(
                rx.heading("Seleccionar tarjeta", size="4"),
                rx.select(
                    GastoState.tarjetas_options,
                    value=GastoState.tarjeta_id,
                    on_change=[GastoState.set_tarjeta_id, GastoState.load_gastos],
                    width="100%",
                ),
                rx.text(
                    rx.cond(
                        GastoState.tarjeta_es_titular,
                        "Modo titular: podés editar todos los gastos",
                        "Modo extensión: podés editar solo tus gastos",
                    ),
                    color="gray",
                    font_size="sm",
                ),
                width="100%",
                spacing="2",
            ),
            rx.vstack(
                rx.heading(
                    rx.cond(
                        GastoState.gasto_id_editando.is_not_none(),
                        "Editar gasto",
                        "Nuevo gasto",
                    ),
                    size="5",
                ),
                rx.form(
                    rx.vstack(
                        rx.input(
                            placeholder="Monto (ej: 5000)",
                            value=GastoState.monto,
                            on_change=GastoState.set_monto,
                            width="100%",
                        ),
                        rx.input(
                            placeholder="Fecha (YYYY-MM-DD)",
                            value=GastoState.fecha,
                            on_change=GastoState.set_fecha,
                            width="100%",
                        ),
                        rx.input(
                            placeholder="Descripción",
                            value=GastoState.descripcion,
                            on_change=GastoState.set_descripcion,
                            width="100%",
                        ),
                        rx.select(
                            ["efectivo", "debito", "credito"],
                            value=GastoState.forma_pago,
                            on_change=GastoState.set_forma_pago,
                            width="100%",
                        ),
                        rx.input(
                            placeholder="Cantidad de cuotas",
                            value=GastoState.cantidad_cuotas,
                            on_change=GastoState.set_cantidad_cuotas,
                            width="100%",
                        ),
                        rx.select(
                            GastoState.categorias_options,
                            value=GastoState.categoria_option,
                            on_change=GastoState.set_categoria_option,
                            width="100%",
                            placeholder="Seleccionar categoría",
                        ),
                        rx.select(
                            GastoState.tarjetas_form_options,
                            value=GastoState.tarjeta_id_form,
                            on_change=GastoState.set_tarjeta_id_form,
                            width="100%",
                            placeholder="Seleccionar tarjeta (vacío si efectivo)",
                        ),
                        rx.hstack(
                            rx.button(
                                rx.cond(
                                    GastoState.gasto_id_editando.is_not_none(),
                                    "Guardar cambios",
                                    "Crear gasto",
                                ),
                                type="button",
                                on_click=GastoState.save,
                                width="100%",
                            ),
                            rx.button(
                                "Cancelar",
                                type="button",
                                on_click=GastoState.start_create,
                                variant="outline",
                                width="100%",
                            ),
                            width="100%",
                            spacing="2",
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    reset_on_submit=False,
                    width="100%",
                ),
                width="100%",
                padding="4",
                border="1px solid #E5E7EB",
                border_radius="8px",
            ),
            rx.hstack(
                rx.heading("Gastos", size="5"),
                rx.spacer(),
                rx.button(
                    "Refrescar",
                    on_click=GastoState.load_gastos,
                    variant="outline",
                ),
                width="100%",
                align_items="center",
            ),
            rx.cond(
                GastoState.gastos,
                rx.vstack(
                    rx.foreach(GastoState.gastos, _gasto_row),
                    spacing="3",
                    width="100%",
                ),
                rx.callout(
                    "No hay gastos para la tarjeta seleccionada",
                    icon="info",
                    color_scheme="gray",
                ),
            ),
            spacing="4",
            width="100%",
            padding_top="8",
        ),
        max_width="900px",
        on_mount=[
            GastoState.load_tarjetas,
            GastoState.load_categorias,
            GastoState.load_gastos,
        ],
    )

import reflex as rx

from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.tarjeta_state import TarjetaState


def _tarjeta_row(t: Tarjeta) -> rx.Component:
    principal = rx.cond(
        t.tarjeta_principal_id.is_not_none(),
        rx.text(f"Principal: {t.tarjeta_principal_id}"),
        rx.text("Principal: -"),
    )

    credito_info = rx.cond(
        t.tipo == "credito",
        rx.text(
            f"Límite: {t.limite} | Cierre: {t.dia_cierre} | Venc.: {t.dia_vencimiento}"
        ),
        rx.text(""),
    )

    return rx.hstack(
        rx.vstack(
            rx.heading(f"{t.nombre}", size="4"),
            rx.text(f"Banco: {t.banco}"),
            rx.text(f"Tipo: {t.tipo}"),
            principal,
            credito_info,
            spacing="1",
            align_items="start",
            width="100%",
        ),
        rx.spacer(),
        rx.hstack(
            rx.cond(
                (t.tipo == "credito") & (t.tarjeta_principal_id.is_none()),
                rx.button(
                    "Extensiones",
                    on_click=lambda tarjeta_id=t.id: (
                        TarjetaState.seleccionar_tarjeta_principal(tarjeta_id)
                    ),
                    variant="outline",
                    size="2",
                ),
                rx.fragment(),
            ),
            rx.button(
                "Editar",
                on_click=lambda tarjeta_id=t.id: TarjetaState.start_edit(tarjeta_id),
                variant="outline",
                size="2",
            ),
            rx.button(
                "Eliminar",
                on_click=lambda tarjeta_id=t.id: TarjetaState.delete(tarjeta_id),
                color_scheme="red",
                variant="outline",
                size="2",
            ),
            spacing="2",
        ),
        width="100%",
        padding="3",
        border="1px solid #E5E7EB",
        border_radius="8px",
        align_items="center",
    )


def _extension_row(t: Tarjeta) -> rx.Component:
    return rx.hstack(
        rx.text(t.nombre),
        rx.spacer(),
        rx.text(f"Usuario: {t.usuario_id}"),
        width="100%",
        padding="2",
        border="1px solid #E5E7EB",
        border_radius="8px",
    )


def tarjetas_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.hstack(
                rx.heading("Tarjetas", size="7"),
                rx.spacer(),
                rx.link("Inicio", href="/"),
                rx.link("Categorías", href="/categorias"),
                rx.link("Gastos", href="/gastos"),
                rx.link("Reporte mensual", href="/reporte-mensual"),
                rx.button("Logout", on_click=AuthState.logout),
                width="100%",
                align_items="center",
            ),
            rx.cond(
                TarjetaState.error,
                rx.callout(
                    TarjetaState.error,
                    icon="triangle_alert",
                    color_scheme="red",
                ),
                rx.fragment(),
            ),
            rx.cond(
                TarjetaState.success,
                rx.callout(
                    TarjetaState.success,
                    icon="check",
                    color_scheme="green",
                ),
                rx.fragment(),
            ),
            rx.vstack(
                rx.heading(
                    rx.cond(
                        TarjetaState.tarjeta_id_editando.is_not_none(),
                        "Editar tarjeta",
                        "Nueva tarjeta",
                    ),
                    size="5",
                ),
                rx.form(
                    rx.vstack(
                        rx.input(
                            name="nombre",
                            placeholder="Nombre (ej: Visa Oro)",
                            value=TarjetaState.nombre,
                            on_change=TarjetaState.set_nombre,
                            width="100%",
                        ),
                        rx.input(
                            name="banco",
                            placeholder="Banco (ej: Galicia)",
                            value=TarjetaState.banco,
                            on_change=TarjetaState.set_banco,
                            width="100%",
                        ),
                        rx.select(
                            ["debito", "credito"],
                            value=TarjetaState.tipo,
                            on_change=TarjetaState.set_tipo,
                            width="100%",
                        ),
                        rx.input(
                            name="tarjeta_principal_id",
                            placeholder="Tarjeta principal id (opcional)",
                            value=TarjetaState.tarjeta_principal_id,
                            on_change=TarjetaState.set_tarjeta_principal_id,
                            width="100%",
                        ),
                        rx.cond(
                            TarjetaState.tipo == "credito",
                            rx.vstack(
                                rx.input(
                                    name="limite",
                                    placeholder="Límite (ej: 100000)",
                                    value=TarjetaState.limite,
                                    on_change=TarjetaState.set_limite,
                                    width="100%",
                                ),
                                rx.cond(
                                    (TarjetaState.tarjeta_principal_id == ""),
                                    rx.checkbox(
                                        "Permitir que las extensiones vean mis gastos",
                                        checked=TarjetaState.compartir_gastos,
                                        on_change=TarjetaState.set_compartir_gastos,
                                    ),
                                    rx.fragment(),
                                ),
                                rx.input(
                                    name="dia_cierre",
                                    placeholder="Día de cierre (1-31)",
                                    value=TarjetaState.dia_cierre,
                                    on_change=TarjetaState.set_dia_cierre,
                                    width="100%",
                                ),
                                rx.input(
                                    name="dia_vencimiento",
                                    placeholder="Día de vencimiento (1-31)",
                                    value=TarjetaState.dia_vencimiento,
                                    on_change=TarjetaState.set_dia_vencimiento,
                                    width="100%",
                                ),
                                spacing="2",
                                width="100%",
                            ),
                            rx.fragment(),
                        ),
                        rx.hstack(
                            rx.button(
                                rx.cond(
                                    TarjetaState.tarjeta_id_editando.is_not_none(),
                                    "Guardar cambios",
                                    "Crear tarjeta",
                                ),
                                type="button",
                                on_click=TarjetaState.save,
                                width="100%",
                            ),
                            rx.button(
                                "Cancelar",
                                type="button",
                                on_click=TarjetaState.start_create,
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
            rx.cond(
                TarjetaState.tarjeta_principal_seleccionada_id.is_not_none(),
                rx.vstack(
                    rx.heading("Extensiones", size="5"),
                    rx.cond(
                        TarjetaState.extension_error,
                        rx.callout(
                            TarjetaState.extension_error,
                            icon="triangle_alert",
                            color_scheme="red",
                        ),
                        rx.fragment(),
                    ),
                    rx.cond(
                        TarjetaState.extension_success,
                        rx.callout(
                            TarjetaState.extension_success,
                            icon="check",
                            color_scheme="green",
                        ),
                        rx.fragment(),
                    ),
                    rx.vstack(
                        rx.input(
                            placeholder="Email del usuario",
                            value=TarjetaState.extension_email,
                            on_change=TarjetaState.set_extension_email,
                            width="100%",
                        ),
                        rx.button(
                            "Verificar usuario",
                            type="button",
                            on_click=TarjetaState.buscar_usuario_por_email,
                            variant="outline",
                        ),
                        rx.cond(
                            TarjetaState.usuario_encontrado_nombre,
                            rx.text(
                                TarjetaState.usuario_encontrado_nombre,
                                color="green",
                                font_size="sm",
                            ),
                            rx.fragment(),
                        ),
                        rx.input(
                            placeholder="Nombre en la tarjeta",
                            value=TarjetaState.extension_nombre,
                            on_change=TarjetaState.set_extension_nombre,
                            width="100%",
                        ),
                        rx.button(
                            "Crear extensión",
                            type="button",
                            on_click=lambda tarjeta_id=TarjetaState.tarjeta_principal_seleccionada_id: (
                                TarjetaState.crear_extension(tarjeta_id)
                            ),
                            width="100%",
                        ),
                        width="100%",
                        spacing="2",
                    ),
                    rx.cond(
                        TarjetaState.extensiones,
                        rx.vstack(
                            rx.foreach(TarjetaState.extensiones, _extension_row),
                            width="100%",
                            spacing="2",
                        ),
                        rx.callout(
                            "Esta tarjeta todavía no tiene extensiones",
                            icon="info",
                            color_scheme="gray",
                        ),
                    ),
                    width="100%",
                    padding="4",
                    border="1px solid #E5E7EB",
                    border_radius="8px",
                    spacing="3",
                ),
                rx.fragment(),
            ),
            rx.hstack(
                rx.heading("Mis tarjetas", size="5"),
                rx.spacer(),
                rx.button(
                    "Refrescar",
                    on_click=TarjetaState.load_tarjetas,
                    variant="outline",
                ),
                width="100%",
                align_items="center",
            ),
            rx.cond(
                TarjetaState.tarjetas,
                rx.vstack(
                    rx.foreach(TarjetaState.tarjetas, _tarjeta_row),
                    spacing="3",
                    width="100%",
                ),
                rx.callout(
                    "Todavía no tenés tarjetas creadas",
                    icon="info",
                    color_scheme="gray",
                ),
            ),
            spacing="4",
            width="100%",
            padding_top="8",
        ),
        max_width="900px",
        on_mount=TarjetaState.load_tarjetas,
    )

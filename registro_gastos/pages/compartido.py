import reflex as rx
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.vinculo_state import VinculoState
from registro_gastos.state.compartido_state import CompartidoState
from registro_gastos.components.layout import base_layout
from registro_gastos.components.cards import card_container
from registro_gastos.components.feedback import empty_state, skeleton_list_item


def _vinculo_item(usuario) -> rx.Component:
    return card_container(
        rx.hstack(
            rx.box(
                rx.box("person", class_name="material-symbols-outlined"),
                class_name="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center text-blue-600",
            ),
            rx.vstack(
                rx.text(
                    usuario.nombre,
                    class_name="font-bold text-slate-800 dark:text-slate-100",
                ),
                rx.text(usuario.email, class_name="text-xs text-slate-500"),
                spacing="0",
                align_items="start",
            ),
            rx.spacer(),
            # rx.button(
            #     rx.box("link_off", class_name="material-symbols-outlined text-red-500"),
            #     variant="ghost", size="1",
            #     # on_click=lambda: VinculoState.eliminar_vinculo(...) # Necesitaríamos el ID del vínculo
            # ),
            spacing="3",
            align_items="center",
            width="100%",
        ),
        class_name="p-3 mb-2",
    )


def _invitacion_recibida(inv) -> rx.Component:
    return card_container(
        rx.vstack(
            rx.hstack(
                rx.box(
                    rx.box("mail", class_name="material-symbols-outlined"),
                    class_name="w-8 h-8 rounded-full bg-amber-100 flex items-center justify-center text-amber-600",
                ),
                rx.text(
                    f"Invitación de: {inv.emisor_id}", class_name="text-sm font-medium"
                ),  # Idealmente mostrar nombre
                spacing="2",
                align_items="center",
            ),
            rx.hstack(
                rx.button(
                    "Aceptar",
                    color_scheme="green",
                    size="1",
                    on_click=lambda: VinculoState.aceptar_invitacion(inv.id),
                ),
                rx.button(
                    "Rechazar",
                    color_scheme="red",
                    variant="soft",
                    size="1",
                    on_click=lambda: VinculoState.rechazar_invitacion(inv.id),
                ),
                spacing="2",
                width="100%",
                justify_content="end",
            ),
            width="100%",
            spacing="3",
        ),
        class_name="p-3 border-l-4 border-amber-400 mb-2",
    )


def _gasto_compartido_item(g: dict) -> rx.Component:
    return card_container(
        rx.hstack(
            rx.box(
                rx.box(g["categoria_icono"], class_name="text-xl"),
                class_name="w-12 h-12 rounded-xl bg-slate-100 dark:bg-slate-800 flex items-center justify-center",
            ),
            rx.vstack(
                rx.text(
                    g["descripcion"],
                    class_name="font-bold text-slate-800 dark:text-slate-100 truncate",
                ),
                rx.hstack(
                    rx.text(
                        g["usuario_nombre"],
                        class_name=rx.cond(
                            g["es_propio"],
                            "text-[10px] bg-blue-100 text-blue-600 px-1.5 py-0.5 rounded font-bold",
                            "text-[10px] bg-purple-100 text-purple-600 px-1.5 py-0.5 rounded font-bold",
                        ),
                    ),
                    rx.text(g["fecha"], class_name="text-xs text-slate-400"),
                    spacing="2",
                    align_items="center",
                ),
                spacing="0",
                align_items="start",
            ),
            rx.spacer(),
            rx.text(
                f"${g['monto']:.2f}",
                class_name="font-bold text-slate-800 dark:text-slate-100",
            ),
            spacing="3",
            align_items="center",
            width="100%",
        ),
        class_name="p-3 mb-2",
    )


def _gastos_compartidos_skeleton() -> rx.Component:
    return rx.vstack(
        skeleton_list_item(),
        skeleton_list_item(),
        skeleton_list_item(),
        width="100%",
        spacing="2",
    )


def compartido_page() -> rx.Component:
    return base_layout(
        rx.box(
            rx.vstack(
                rx.heading("Vista Compartida", class_name="text-2xl font-bold mb-4"),
                rx.tabs.root(
                    rx.tabs.list(
                        rx.tabs.trigger("Gastos", value="gastos"),
                        rx.tabs.trigger("Gestionar", value="gestionar"),
                    ),
                    rx.tabs.content(
                        rx.vstack(
                            # Filtros de gastos compartidos
                            rx.hstack(
                                rx.select(
                                    CompartidoState.opciones_usuarios_filtro,
                                    placeholder="Filtrar por usuario",
                                    value=CompartidoState.usuario_id_filtro,
                                    on_change=CompartidoState.set_usuario_id_filtro,
                                    class_name="flex-1",
                                ),
                                width="100%",
                                py="4",
                            ),
                            rx.cond(
                                CompartidoState.is_loading_gastos,
                                _gastos_compartidos_skeleton(),
                                rx.cond(
                                    CompartidoState.gastos,
                                    rx.foreach(
                                        CompartidoState.gastos, _gasto_compartido_item
                                    ),
                                    empty_state(
                                        "group",
                                        "No hay gastos compartidos para mostrar",
                                    ),
                                ),
                            ),
                            width="100%",
                            spacing="0",
                        ),
                        value="gastos",
                        on_mount=CompartidoState.cargar_datos,
                    ),
                    rx.tabs.content(
                        rx.vstack(
                            rx.heading(
                                "Invitar a alguien", size="3", class_name="mt-6 mb-2"
                            ),
                            rx.form(
                                rx.hstack(
                                    rx.input(
                                        placeholder="Email de tu pareja o familiar",
                                        name="email_invitado",
                                        value=VinculoState.email_invitado,
                                        on_change=VinculoState.set_email_invitado,
                                        class_name="flex-1",
                                    ),
                                    rx.button(
                                        "Invitar", type="submit", color_scheme="blue"
                                    ),
                                    width="100%",
                                ),
                                on_submit=VinculoState.enviar_invitacion,
                                width="100%",
                            ),
                            rx.heading(
                                "Invitaciones Recibidas",
                                size="3",
                                class_name="mt-8 mb-2",
                            ),
                            rx.cond(
                                VinculoState.invitaciones_recibidas,
                                rx.foreach(
                                    VinculoState.invitaciones_recibidas,
                                    _invitacion_recibida,
                                ),
                                empty_state(
                                    "mail",
                                    "No tenés invitaciones pendientes",
                                ),
                            ),
                            rx.heading(
                                "Usuarios Vinculados", size="3", class_name="mt-8 mb-2"
                            ),
                            rx.cond(
                                VinculoState.usuarios_vinculados,
                                rx.foreach(
                                    VinculoState.usuarios_vinculados, _vinculo_item
                                ),
                                empty_state(
                                    "group",
                                    "Todavía no tenés vínculos activos",
                                ),
                            ),
                            width="100%",
                            spacing="0",
                        ),
                        value="gestionar",
                        on_mount=[
                            VinculoState.cargar_vinculos,
                            VinculoState.cargar_invitaciones,
                        ],
                    ),
                    default_value="gastos",
                    width="100%",
                ),
                width="100%",
                spacing="0",
                padding="4",
            ),
            class_name="pb-24",
        ),
        active_page="compartido",
    )

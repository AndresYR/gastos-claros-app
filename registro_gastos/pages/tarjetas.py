import reflex as rx
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.tarjeta_state import TarjetaState
from registro_gastos.state.vinculo_state import VinculoState
from registro_gastos.components.layout import base_layout
from registro_gastos.components.cards import card_container
from registro_gastos.components.modals import modal_overlay, modal_header
from registro_gastos.components.feedback import empty_state, skeleton_list_item


def _card_item(t: Tarjeta) -> rx.Component:
    is_credito = t.tipo == "credito"
    is_titular = t.tarjeta_principal_id is None

    border_color = rx.cond(is_credito, "border-[#2094f3]", "border-green-500")
    icon_name = rx.cond(is_credito, "credit_card", "account_balance_wallet")
    icon_color = rx.cond(is_credito, "text-[#2094f3]", "text-green-500")
    badge_bg = rx.cond(
        is_credito, "bg-[#2094f3]/10", "bg-green-100 dark:bg-green-900/30"
    )
    badge_text_color = rx.cond(
        is_credito, "text-[#2094f3]", "text-green-600 dark:text-green-400"
    )

    return card_container(
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.box(
                        rx.box(
                            icon_name,
                            class_name=f"material-symbols-outlined {icon_color}",
                        ),
                        class_name="h-10 w-16 bg-slate-100 dark:bg-slate-800 rounded-md flex items-center justify-center overflow-hidden",
                    ),
                    rx.spacer(),
                    rx.box(
                        rx.text(
                            rx.cond(is_titular, t.tipo.upper(), "EXTENSIÓN"),
                            class_name=f"px-2 py-1 {badge_text_color} text-[10px] font-bold rounded uppercase",
                        ),
                        class_name=badge_bg,
                    ),
                    width="100%",
                    align_items="start",
                    margin_bottom="3",
                ),
                rx.heading(t.nombre, class_name="font-bold text-lg"),
                rx.text(
                    t.banco,
                    class_name="text-sm text-slate-500 dark:text-slate-400 mb-4",
                ),
                rx.cond(
                    is_credito,
                    rx.grid(
                        rx.vstack(
                            rx.text(
                                "Cierre",
                                class_name="text-[10px] uppercase text-slate-400 font-semibold",
                            ),
                            rx.text(
                                t.dia_cierre.to_string(),
                                class_name="text-sm font-medium",
                            ),
                            spacing="0",
                            align_items="start",
                        ),
                        rx.vstack(
                            rx.text(
                                "Vencimiento",
                                class_name="text-[10px] uppercase text-slate-400 font-semibold",
                            ),
                            rx.text(
                                t.dia_vencimiento.to_string(),
                                class_name="text-sm font-medium text-red-500",
                            ),
                            spacing="0",
                            align_items="start",
                        ),
                        columns="2",
                        spacing="2",
                        class_name="pt-3 border-t border-slate-50 dark:border-slate-800 w-full",
                    ),
                    rx.box(
                        rx.vstack(
                            rx.text(
                                "Tipo de Tarjeta",
                                class_name="text-[10px] uppercase text-slate-400 font-semibold",
                            ),
                            rx.text("Débito", class_name="text-sm font-medium"),
                            spacing="0",
                            align_items="start",
                        ),
                        class_name="pt-3 border-t border-slate-50 dark:border-slate-800 w-full",
                    ),
                ),
                rx.hstack(
                    rx.cond(
                        is_credito
                        & is_titular
                        & (VinculoState.usuarios_vinculados.length() > 0),
                        rx.button(
                            rx.hstack(
                                rx.box(
                                    "person_add",
                                    class_name="material-symbols-outlined text-sm",
                                ),
                                rx.text(
                                    "Extensión",
                                    class_name="text-[10px] font-bold uppercase",
                                ),
                                spacing="1",
                            ),
                            on_click=lambda: TarjetaState.toggle_modal_extension(t.id),
                            variant="soft",
                            size="1",
                            color_scheme="blue",
                        ),
                    ),
                    rx.spacer(),
                    rx.button(
                        rx.box("edit", class_name="material-symbols-outlined text-sm"),
                        on_click=lambda: [
                            TarjetaState.start_edit(t.id),
                            TarjetaState.set_mostrar_formulario(True),
                        ],
                        variant="ghost",
                        size="1",
                        color_scheme="gray",
                    ),
                    rx.button(
                        rx.box(
                            "delete", class_name="material-symbols-outlined text-sm"
                        ),
                        on_click=lambda: TarjetaState.delete(t.id),
                        variant="ghost",
                        size="1",
                        color_scheme="red",
                    ),
                    spacing="2",
                    class_name="mt-2 pt-2 border-t border-slate-50 dark:border-slate-800 w-full justify-end",
                ),
                spacing="1",
                align_items="start",
            ),
            class_name="p-4",
        ),
        class_name=f"border-l-4 {border_color}",
    )


def _tarjetas_skeleton() -> rx.Component:
    return rx.grid(
        skeleton_list_item(),
        skeleton_list_item(),
        skeleton_list_item(),
        columns="1",
        spacing="4",
        width="100%",
    )


def _modal_extension() -> rx.Component:
    return modal_overlay(
        rx.vstack(
            modal_header(
                "Nueva Extensión Familiar",
                on_close=lambda: TarjetaState.toggle_modal_extension(),
            ),
            rx.form(
                rx.vstack(
                    rx.box(
                        rx.text(
                            "Vas a otorgar una extensión de tu tarjeta a un familiar vinculado. El familiar podrá registrar gastos que verás en tu resumen.",
                            class_name="text-xs text-slate-500 mb-6 bg-blue-50 dark:bg-blue-900/20 p-3 rounded-lg border border-blue-100 dark:border-blue-800",
                        ),
                    ),
                    rx.vstack(
                        rx.text(
                            "Seleccionar Familiar",
                            class_name="text-xs font-semibold text-slate-500 mb-1",
                        ),
                        rx.select(
                            VinculoState.opciones_usuarios_vinculados,
                            value=TarjetaState.beneficiario_id,
                            on_change=TarjetaState.set_beneficiario_id,
                            placeholder="Selecciona un familiar...",
                            class_name="w-full h-11 px-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] text-sm",
                        ),
                        width="100%",
                        spacing="0",
                        align_items="start",
                    ),
                    rx.vstack(
                        rx.text(
                            "Nombre de la extensión (alias)",
                            class_name="text-xs font-semibold text-slate-500 mb-1 mt-4",
                        ),
                        rx.el.input(
                            placeholder="Ej: Visa Extensión Juan",
                            name="extension_nombre",
                            value=TarjetaState.extension_nombre,
                            on_change=TarjetaState.set_extension_nombre,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                        ),
                        width="100%",
                        spacing="0",
                        align_items="start",
                    ),
                    rx.button(
                        "Crear Extensión",
                        type="submit",
                        class_name="w-full py-4 rounded-xl bg-[#2094f3] text-white font-bold shadow-lg shadow-[#2094f3]/25 mt-6 transition-all active:scale-95",
                    ),
                    spacing="0",
                    width="100%",
                ),
                on_submit=TarjetaState.crear_extension,
            ),
            width="100%",
            spacing="0",
        ),
        on_close=TarjetaState.toggle_modal_extension,
    )


def _tarjeta_form() -> rx.Component:
    return modal_overlay(
        rx.vstack(
            modal_header(
                rx.cond(
                    TarjetaState.tarjeta_id_editando, "Editar Tarjeta", "Nueva Tarjeta"
                ),
                on_close=TarjetaState.toggle_formulario,
            ),
            rx.form(
                rx.vstack(
                    rx.vstack(
                        rx.text(
                            "Nombre de la tarjeta",
                            class_name="text-xs font-semibold text-slate-500 mb-1",
                        ),
                        rx.el.input(
                            placeholder="Ej: Mi Débito Galicia",
                            value=TarjetaState.nombre,
                            on_change=TarjetaState.set_nombre,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                        ),
                        width="100%",
                        spacing="0",
                        align_items="start",
                    ),
                    rx.vstack(
                        rx.text(
                            "Banco emisor",
                            class_name="text-xs font-semibold text-slate-500 mb-1",
                        ),
                        rx.el.input(
                            placeholder="Ej: Galicia, Santander...",
                            value=TarjetaState.banco,
                            on_change=TarjetaState.set_banco,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                        ),
                        width="100%",
                        spacing="0",
                        align_items="start",
                    ),
                    rx.vstack(
                        rx.text(
                            "Tipo de tarjeta",
                            class_name="text-xs font-semibold text-slate-500 mb-1",
                        ),
                        rx.select(
                            ["debito", "credito"],
                            value=TarjetaState.tipo,
                            on_change=TarjetaState.set_tipo,
                            class_name="w-full h-11 px-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] text-sm",
                        ),
                        width="100%",
                        spacing="0",
                        align_items="start",
                    ),
                    rx.cond(
                        TarjetaState.tipo == "credito",
                        rx.vstack(
                            rx.vstack(
                                rx.text(
                                    "Límite de crédito",
                                    class_name="text-xs font-semibold text-slate-500 mb-1",
                                ),
                                rx.el.input(
                                    placeholder="Ej: 500000",
                                    value=TarjetaState.limite,
                                    on_change=TarjetaState.set_limite,
                                    class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                                ),
                                width="100%",
                                spacing="0",
                                align_items="start",
                            ),
                            rx.grid(
                                rx.vstack(
                                    rx.text(
                                        "Cierre (Día)",
                                        class_name="text-xs font-semibold text-slate-500 mb-1",
                                    ),
                                    rx.el.input(
                                        placeholder="Ej: 20",
                                        value=TarjetaState.dia_cierre,
                                        on_change=TarjetaState.set_dia_cierre,
                                        class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                                    ),
                                    spacing="0",
                                    align_items="start",
                                ),
                                rx.vstack(
                                    rx.text(
                                        "Venc. (Día)",
                                        class_name="text-xs font-semibold text-slate-500 mb-1",
                                    ),
                                    rx.el.input(
                                        placeholder="Ej: 2",
                                        value=TarjetaState.dia_vencimiento,
                                        on_change=TarjetaState.set_dia_vencimiento,
                                        class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                                    ),
                                    spacing="0",
                                    align_items="start",
                                ),
                                columns="2",
                                spacing="3",
                                width="100%",
                            ),
                            rx.hstack(
                                rx.checkbox(
                                    checked=TarjetaState.compartir_gastos,
                                    on_change=TarjetaState.set_compartir_gastos,
                                ),
                                rx.text(
                                    "Compartir con extensiones",
                                    class_name="text-xs text-slate-500",
                                ),
                                spacing="2",
                                align_items="center",
                                width="100%",
                                class_name="pt-1",
                            ),
                            width="100%",
                            spacing="4",
                        ),
                    ),
                    rx.button(
                        rx.cond(
                            TarjetaState.tarjeta_id_editando,
                            "Actualizar",
                            "Crear Tarjeta",
                        ),
                        on_click=TarjetaState.save,
                        class_name="w-full py-4 rounded-xl bg-[#2094f3] text-white font-bold shadow-lg shadow-[#2094f3]/25 mt-4 transition-all active:scale-95",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
            width="100%",
            spacing="0",
        ),
        on_close=TarjetaState.toggle_formulario,
    )


def tarjetas_page() -> rx.Component:
    return base_layout(
        # Header
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.hstack(
                        rx.link(
                            rx.box(
                                "arrow_back_ios",
                                class_name="material-symbols-outlined text-slate-600 dark:text-slate-400",
                            ),
                            href="/",
                        ),
                        rx.heading(
                            "Mis Tarjetas",
                            class_name="text-xl font-bold tracking-tight",
                        ),
                        spacing="3",
                        align_items="center",
                    ),
                    rx.hstack(
                        rx.button(
                            rx.box("search", class_name="material-symbols-outlined"),
                            variant="ghost",
                            size="2",
                        ),
                        rx.button(
                            rx.box("more_vert", class_name="material-symbols-outlined"),
                            variant="ghost",
                            size="2",
                        ),
                        spacing="1",
                    ),
                    justify_content="space-between",
                    align_items="center",
                    width="100%",
                ),
                spacing="0",
                width="100%",
            ),
            class_name="sticky top-0 z-10 bg-[#f5f7f8]/80 dark:bg-[#101a22]/80 backdrop-blur-md px-4 py-4 border-b border-slate-200 dark:border-slate-800",
        ),
        # Main Content
        rx.box(
            rx.vstack(
                # Info Banner
                rx.box(
                    rx.hstack(
                        rx.hstack(
                            rx.box(
                                rx.box("group", class_name="material-symbols-outlined"),
                                class_name="bg-[#2094f3] text-white p-2 rounded-lg",
                            ),
                            rx.vstack(
                                rx.text(
                                    "Gestión Familiar", class_name="font-bold text-sm"
                                ),
                                rx.text(
                                    "Tus extensiones aparecen aquí automáticamente",
                                    class_name="text-xs text-slate-600 dark:text-slate-400",
                                ),
                                spacing="0",
                                align_items="start",
                            ),
                            spacing="3",
                        ),
                        rx.box(
                            "chevron_right",
                            class_name="material-symbols-outlined text-slate-400",
                        ),
                        justify_content="space-between",
                        align_items="center",
                        width="100%",
                    ),
                    class_name="mb-4 p-4 bg-[#2094f3]/10 rounded-xl border border-[#2094f3]/20 w-full",
                ),
                # Cards List
                rx.cond(
                    TarjetaState.is_loading,
                    _tarjetas_skeleton(),
                    rx.cond(
                        TarjetaState.tarjetas,
                        rx.grid(
                            rx.foreach(TarjetaState.tarjetas, _card_item),
                            columns="1",
                            spacing="4",
                            width="100%",
                        ),
                        empty_state("credit_card", "No tienes tarjetas registradas"),
                    ),
                ),
                # Configuration Section
                rx.vstack(
                    rx.heading(
                        "Configuración", class_name="text-lg font-bold mt-8 mb-4"
                    ),
                    rx.vstack(
                        rx.hstack(
                            rx.hstack(
                                rx.box(
                                    "notifications",
                                    class_name="material-symbols-outlined text-slate-500",
                                ),
                                rx.text(
                                    "Recordatorios de vencimiento",
                                    class_name="text-sm font-medium",
                                ),
                                spacing="3",
                            ),
                            rx.box(
                                "chevron_right",
                                class_name="material-symbols-outlined text-slate-400 text-sm",
                            ),
                            justify_content="space-between",
                            width="100%",
                            align_items="center",
                            class_name="p-4 bg-white dark:bg-slate-900 rounded-lg shadow-sm w-full",
                        ),
                        rx.hstack(
                            rx.hstack(
                                rx.box(
                                    "category",
                                    class_name="material-symbols-outlined text-slate-500",
                                ),
                                rx.text(
                                    "Categorías personalizadas",
                                    class_name="text-sm font-medium",
                                ),
                                spacing="3",
                            ),
                            rx.box(
                                "chevron_right",
                                class_name="material-symbols-outlined text-slate-400 text-sm",
                            ),
                            justify_content="space-between",
                            width="100%",
                            align_items="center",
                            class_name="p-4 bg-white dark:bg-slate-900 rounded-lg shadow-sm w-full",
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    align_items="start",
                    width="100%",
                ),
                spacing="4",
                width="100%",
                padding_y="4",
                padding_x="4",
            ),
            width="100%",
        ),
        # Modales
        rx.cond(
            TarjetaState.mostrar_formulario,
            _tarjeta_form(),
        ),
        rx.cond(
            TarjetaState.mostrar_modal_extension,
            _modal_extension(),
        ),
        # Floating Action Button
        rx.button(
            rx.box("add", class_name="material-symbols-outlined text-3xl"),
            on_click=lambda: [
                TarjetaState.start_create(),
                TarjetaState.set_mostrar_formulario(True),
            ],
            class_name="fixed bottom-24 right-6 size-14 rounded-full bg-[#2094f3] shadow-lg shadow-[#2094f3]/40 text-white active:scale-95 transition-transform flex items-center justify-center z-20",
        ),
        active_page="tarjetas",
        on_mount=[TarjetaState.load_tarjetas, VinculoState.cargar_vinculos],
    )

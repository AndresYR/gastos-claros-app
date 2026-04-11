import reflex as rx
from registro_gastos.models.gasto import Gasto
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.models.categoria import Categoria
from registro_gastos.state.gasto_state import GastoState
from registro_gastos.state.gasto_form_state import GastoFormState
from registro_gastos.state.gasto_filter_state import GastoFilterState
from registro_gastos.components.layout import base_layout
from registro_gastos.components.cards import card_container
from registro_gastos.components.modals import modal_overlay, modal_header
from registro_gastos.components.feedback import empty_state, skeleton_list_item


def _gasto_item(g: Gasto) -> rx.Component:
    return card_container(
        rx.hstack(
            rx.box(
                rx.box("receipt_long", class_name="material-symbols-outlined"),
                class_name="w-12 h-12 rounded-xl bg-[#2094f3]/10 flex items-center justify-center text-[#2094f3]",
            ),
            rx.vstack(
                rx.text(
                    rx.cond(g.descripcion, g.descripcion, "Sin descripción"),
                    class_name="font-bold text-slate-800 dark:text-slate-100 truncate",
                ),
                rx.hstack(
                    rx.text(
                        g.forma_pago.upper(),
                        class_name="text-[10px] bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 px-1.5 py-0.5 rounded font-medium",
                    ),
                    rx.text(g.fecha.to_string(), class_name="text-xs text-slate-400"),
                    spacing="2",
                    align_items="center",
                ),
                spacing="0",
                align_items="start",
            ),
            rx.spacer(),
            rx.vstack(
                rx.text(
                    "-",
                    "$",
                    g.monto,
                    class_name="font-bold text-slate-800 dark:text-slate-100",
                ),
                rx.cond(
                    g.cantidad_cuotas > 1,
                    rx.text(
                        g.cantidad_cuotas,
                        " cuotas",
                        class_name="text-[10px] text-[#2094f3] font-bold",
                    ),
                    rx.fragment(),
                ),
                spacing="0",
                align_items="end",
            ),
            rx.menu.root(
                rx.menu.trigger(
                    rx.button(
                        rx.box(
                            "more_vert",
                            class_name="material-symbols-outlined text-slate-400",
                        ),
                        variant="ghost",
                        size="1",
                    )
                ),
                rx.menu.content(
                    rx.menu.item(
                        "Editar",
                        on_click=lambda: [
                            GastoFormState.start_edit(g.id),
                            GastoFormState.set_mostrar_formulario(True),
                        ],
                    ),
                    rx.menu.separator(),
                    rx.menu.item(
                        "Eliminar",
                        color_scheme="red",
                        on_click=lambda: GastoFormState.delete(g.id),
                    ),
                ),
            ),
            spacing="3",
            align_items="center",
            width="100%",
        ),
        class_name="p-3",
    )


def _gastos_skeleton() -> rx.Component:
    return rx.vstack(
        skeleton_list_item(),
        skeleton_list_item(),
        skeleton_list_item(),
        spacing="3",
        width="100%",
        padding="4",
    )


def _mini_card(t: Tarjeta) -> rx.Component:
    is_selected = GastoFormState.tarjeta_id_form == t.id.to_string()

    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.box(
                    rx.cond(t.tipo == "credito", "credit_card", "payments"),
                    class_name="material-symbols-outlined text-sm opacity-70",
                ),
                rx.spacer(),
                rx.cond(
                    is_selected,
                    rx.box(
                        "check_circle", class_name="material-symbols-outlined text-base"
                    ),
                    rx.fragment(),
                ),
                width="100%",
                align_items="center",
            ),
            rx.vstack(
                rx.text(
                    t.nombre,
                    class_name="text-[11px] font-bold truncate w-full leading-tight",
                ),
                rx.text(
                    t.banco,
                    class_name="text-[9px] opacity-80 truncate w-full leading-tight",
                ),
                spacing="0",
                align_items="start",
                width="100%",
            ),
            spacing="2",
            align_items="start",
            justify_content="center",
            height="100%",
        ),
        on_click=lambda: GastoFormState.set_tarjeta_id_form(t.id.to_string()),
        class_name=rx.cond(
            is_selected,
            "w-28 h-20 p-2.5 rounded-xl bg-[#2094f3] text-white shadow-lg shadow-[#2094f3]/30 shrink-0 cursor-pointer transition-all border-2 border-[#2094f3]",
            "w-28 h-20 p-2.5 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400 shrink-0 cursor-pointer hover:border-[#2094f3]/50 transition-all border-2 border-transparent",
        ),
    )


def _gasto_form() -> rx.Component:
    return modal_overlay(
        rx.vstack(
            modal_header(
                rx.cond(
                    GastoFormState.gasto_id_editando, "Editar Gasto", "Nuevo Gasto"
                ),
                on_close=GastoFormState.toggle_formulario,
            ),
            rx.form(
                rx.vstack(
                    # Monto centralizado
                    rx.vstack(
                        rx.text(
                            "MONTO",
                            class_name="text-slate-500 text-[10px] font-bold tracking-widest",
                        ),
                        rx.hstack(
                            rx.text(
                                "$", class_name="text-3xl font-bold text-slate-400"
                            ),
                            rx.el.input(
                                placeholder="0,00",
                                value=GastoFormState.monto,
                                on_change=GastoFormState.set_monto,
                                class_name="text-4xl font-bold bg-transparent border-none focus:ring-0 text-slate-900 dark:text-slate-100 p-0 text-center w-40 outline-none",
                            ),
                            spacing="1",
                            align_items="center",
                        ),
                        class_name="py-4 w-full border-b border-slate-100 dark:border-slate-800 mb-4",
                        align_items="center",
                    ),
                    rx.grid(
                        rx.vstack(
                            rx.text(
                                "Fecha",
                                class_name="text-xs font-semibold text-slate-500 mb-1",
                            ),
                            rx.el.input(
                                type="date",
                                value=GastoFormState.fecha,
                                on_change=GastoFormState.set_fecha,
                                class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                            ),
                            spacing="0",
                            align_items="start",
                        ),
                        rx.vstack(
                            rx.text(
                                "Descripción",
                                class_name="text-xs font-semibold text-slate-500 mb-1",
                            ),
                            rx.el.input(
                                placeholder="Ej: Supermercado",
                                value=GastoFormState.descripcion,
                                on_change=GastoFormState.set_descripcion,
                                class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                            ),
                            spacing="0",
                            align_items="start",
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text(
                            "Categoría",
                            class_name="text-xs font-semibold text-slate-500 mb-1 mt-4",
                        ),
                        rx.select(
                            GastoState.categorias_options,
                            value=GastoFormState.categoria_option,
                            on_change=GastoFormState.set_categoria_option,
                            class_name="w-full h-11 px-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] text-sm",
                        ),
                        spacing="0",
                        align_items="start",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text(
                            "Método de pago",
                            class_name="text-xs font-semibold text-slate-500 mb-1 mt-4",
                        ),
                        rx.grid(
                            rx.button(
                                "Efectivo",
                                on_click=lambda: GastoFormState.set_forma_pago(
                                    "efectivo"
                                ),
                                class_name=rx.cond(
                                    GastoFormState.forma_pago == "efectivo",
                                    "bg-[#2094f3] text-white",
                                    "bg-slate-100 dark:bg-slate-800 text-slate-500",
                                ),
                                size="2",
                                variant="surface",
                                radius="full",
                            ),
                            rx.button(
                                "Débito",
                                on_click=lambda: GastoFormState.set_forma_pago(
                                    "debito"
                                ),
                                class_name=rx.cond(
                                    GastoFormState.forma_pago == "debito",
                                    "bg-[#2094f3] text-white",
                                    "bg-slate-100 dark:bg-slate-800 text-slate-500",
                                ),
                                size="2",
                                variant="surface",
                                radius="full",
                            ),
                            rx.button(
                                "Crédito",
                                on_click=lambda: GastoFormState.set_forma_pago(
                                    "credito"
                                ),
                                class_name=rx.cond(
                                    GastoFormState.forma_pago == "credito",
                                    "bg-[#2094f3] text-white",
                                    "bg-slate-100 dark:bg-slate-800 text-slate-500",
                                ),
                                size="2",
                                variant="surface",
                                radius="full",
                            ),
                            columns="3",
                            spacing="2",
                            width="100%",
                        ),
                        spacing="2",
                        align_items="start",
                        width="100%",
                    ),
                    rx.cond(
                        GastoFormState.forma_pago != "efectivo",
                        rx.vstack(
                            rx.text(
                                "Seleccionar Tarjeta",
                                class_name="text-xs font-semibold text-slate-500 mb-1 mt-4",
                            ),
                            rx.box(
                                rx.hstack(
                                    rx.foreach(
                                        GastoState.tarjetas,
                                        lambda t: rx.cond(
                                            t.tipo == GastoFormState.forma_pago,
                                            _mini_card(t),
                                            rx.fragment(),
                                        ),
                                    ),
                                    spacing="3",
                                    padding_bottom="2",
                                ),
                                class_name="w-full overflow-x-auto no-scrollbar pb-2 flex",
                            ),
                            spacing="0",
                            align_items="start",
                            width="100%",
                        ),
                    ),
                    rx.cond(
                        GastoFormState.forma_pago == "credito",
                        rx.vstack(
                            rx.text(
                                "Cuotas",
                                class_name="text-xs font-semibold text-slate-500 mb-1 mt-4",
                            ),
                            rx.select(
                                ["1", "3", "6", "12", "18", "24"],
                                value=GastoFormState.cantidad_cuotas,
                                on_change=GastoFormState.set_cantidad_cuotas,
                                class_name="w-full h-11 px-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] text-sm",
                            ),
                            spacing="0",
                            align_items="start",
                            width="100%",
                        ),
                    ),
                    rx.button(
                        rx.cond(
                            GastoFormState.gasto_id_editando,
                            "Actualizar Gasto",
                            "Guardar Gasto",
                        ),
                        on_click=GastoFormState.save,
                        class_name="w-full bg-[#2094f3] text-white font-bold py-4 rounded-xl shadow-lg shadow-[#2094f3]/25 mt-8 transition-all active:scale-95",
                    ),
                    spacing="0",
                    width="100%",
                ),
            ),
            width="100%",
            spacing="0",
        ),
        on_close=GastoFormState.toggle_formulario,
    )


def _active_filters_summary() -> rx.Component:
    return rx.cond(
        GastoFilterState.filtros_activos_count > 0,
        rx.box(
            rx.hstack(
                rx.hstack(
                    rx.box(
                        "filter_alt",
                        class_name="material-symbols-outlined text-xs text-[#2094f3]",
                    ),
                    rx.text(
                        f"{GastoFilterState.filtros_activos_count} filtros activos",
                        class_name="text-[11px] font-bold text-[#2094f3]",
                    ),
                    spacing="1",
                    align_items="center",
                    class_name="bg-[#2094f3]/10 px-2 py-1 rounded-full",
                    on_click=GastoFilterState.toggle_filtros,
                    cursor="pointer",
                ),
                rx.spacer(),
                rx.button(
                    "Limpiar",
                    on_click=GastoFilterState.limpiar_filtros,
                    variant="ghost",
                    size="1",
                    class_name="text-[10px] text-slate-400 font-bold uppercase tracking-wider",
                ),
                width="100%",
                align_items="center",
            ),
            class_name="px-4 py-2 bg-white dark:bg-slate-900 border-b border-slate-100 dark:border-slate-800 animate-in slide-in-from-top duration-300",
        ),
        rx.fragment(),
    )


def _filter_drawer() -> rx.Component:
    return rx.box(
        # Backdrop
        rx.box(
            class_name="fixed inset-0 bg-slate-900/40 backdrop-blur-[2px] z-[100] animate-in fade-in duration-300",
            on_click=GastoFilterState.toggle_filtros,
        ),
        # Drawer content
        rx.box(
            rx.vstack(
                # Handle
                rx.box(
                    class_name="w-12 h-1.5 bg-slate-300 dark:bg-slate-700 rounded-full mx-auto mb-4"
                ),
                rx.hstack(
                    rx.heading("Filtros", class_name="text-xl font-bold"),
                    rx.spacer(),
                    rx.button(
                        "Limpiar todo",
                        on_click=GastoFilterState.limpiar_filtros,
                        variant="ghost",
                        size="1",
                        class_name="text-xs text-[#2094f3] font-bold",
                    ),
                    width="100%",
                    align_items="center",
                    margin_bottom="6",
                ),
                rx.vstack(
                    rx.text(
                        "Categoría",
                        class_name="text-sm font-bold text-slate-700 dark:text-slate-200 mb-1",
                    ),
                    rx.select(
                        GastoState.categorias_filtro_options,
                        value=GastoFilterState.categoria_id_filtro,
                        on_change=GastoFilterState.set_categoria_id_filtro,
                        width="100%",
                        variant="surface",
                        class_name="h-12 px-4 rounded-xl bg-slate-100 dark:bg-slate-800 border-none text-sm font-medium focus:ring-2 focus:ring-[#2094f3]",
                    ),
                    spacing="0",
                    align_items="start",
                    width="100%",
                    margin_bottom="5",
                ),
                rx.vstack(
                    rx.text(
                        "Método de Pago",
                        class_name="text-sm font-bold text-slate-700 dark:text-slate-200 mb-1",
                    ),
                    rx.grid(
                        rx.button(
                            "Todos",
                            on_click=lambda: GastoFilterState.set_forma_pago_filtro(
                                "todas"
                            ),
                            class_name=rx.cond(
                                GastoFilterState.forma_pago_filtro == "todas",
                                "bg-[#2094f3] text-white shadow-md shadow-[#2094f3]/20",
                                "bg-slate-100 dark:bg-slate-800 text-slate-500",
                            ),
                            size="3",
                            variant="surface",
                            radius="large",
                            width="100%",
                        ),
                        rx.button(
                            "Efectivo",
                            on_click=lambda: GastoFilterState.set_forma_pago_filtro(
                                "efectivo"
                            ),
                            class_name=rx.cond(
                                GastoFilterState.forma_pago_filtro == "efectivo",
                                "bg-[#2094f3] text-white shadow-md shadow-[#2094f3]/20",
                                "bg-slate-100 dark:bg-slate-800 text-slate-500",
                            ),
                            size="3",
                            variant="surface",
                            radius="large",
                            width="100%",
                        ),
                        rx.button(
                            "Débito",
                            on_click=lambda: GastoFilterState.set_forma_pago_filtro(
                                "debito"
                            ),
                            class_name=rx.cond(
                                GastoFilterState.forma_pago_filtro == "debito",
                                "bg-[#2094f3] text-white shadow-md shadow-[#2094f3]/20",
                                "bg-slate-100 dark:bg-slate-800 text-slate-500",
                            ),
                            size="3",
                            variant="surface",
                            radius="large",
                            width="100%",
                        ),
                        rx.button(
                            "Crédito",
                            on_click=lambda: GastoFilterState.set_forma_pago_filtro(
                                "credito"
                            ),
                            class_name=rx.cond(
                                GastoFilterState.forma_pago_filtro == "credito",
                                "bg-[#2094f3] text-white shadow-md shadow-[#2094f3]/20",
                                "bg-slate-100 dark:bg-slate-800 text-slate-500",
                            ),
                            size="3",
                            variant="surface",
                            radius="large",
                            width="100%",
                        ),
                        columns="4",
                        spacing="2",
                        width="100%",
                    ),
                    spacing="2",
                    align_items="start",
                    width="100%",
                    margin_bottom="5",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text(
                            "Desde",
                            class_name="text-sm font-bold text-slate-700 dark:text-slate-200 mb-1",
                        ),
                        rx.el.input(
                            type="date",
                            value=GastoFilterState.fecha_inicio_filtro,
                            on_change=GastoFilterState.set_fecha_inicio_filtro,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-100 dark:bg-slate-800 border-none text-sm font-medium focus:ring-2 focus:ring-[#2094f3]",
                        ),
                        spacing="0",
                        align_items="start",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text(
                            "Hasta",
                            class_name="text-sm font-bold text-slate-700 dark:text-slate-200 mb-1",
                        ),
                        rx.el.input(
                            type="date",
                            value=GastoFilterState.fecha_fin_filtro,
                            on_change=GastoFilterState.set_fecha_fin_filtro,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-100 dark:bg-slate-800 border-none text-sm font-medium focus:ring-2 focus:ring-[#2094f3]",
                        ),
                        spacing="0",
                        align_items="start",
                        width="100%",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                    margin_bottom="5",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text(
                            "Monto Mín.",
                            class_name="text-sm font-bold text-slate-700 dark:text-slate-200 mb-1",
                        ),
                        rx.el.input(
                            placeholder="$ 0,00",
                            value=GastoFilterState.monto_min_filtro,
                            on_change=GastoFilterState.set_monto_min_filtro,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-100 dark:bg-slate-800 border-none text-sm font-medium focus:ring-2 focus:ring-[#2094f3]",
                        ),
                        spacing="0",
                        align_items="start",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text(
                            "Monto Máx.",
                            class_name="text-sm font-bold text-slate-700 dark:text-slate-200 mb-1",
                        ),
                        rx.el.input(
                            placeholder="Sin límite",
                            value=GastoFilterState.monto_max_filtro,
                            on_change=GastoFilterState.set_monto_max_filtro,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-100 dark:bg-slate-800 border-none text-sm font-medium focus:ring-2 focus:ring-[#2094f3]",
                        ),
                        spacing="0",
                        align_items="start",
                        width="100%",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                    margin_bottom="8",
                ),
                rx.button(
                    "Ver resultados",
                    on_click=GastoFilterState.toggle_filtros,
                    class_name="w-full bg-[#2094f3] text-white font-bold py-4 rounded-xl shadow-lg shadow-[#2094f3]/25 transition-all active:scale-95 mt-4",
                ),
                width="100%",
                spacing="0",
                class_name="bg-white dark:bg-slate-900 rounded-t-[32px] fixed bottom-0 left-0 right-0 z-[101] shadow-[0_-10px_40px_-15px_rgba(0,0,0,0.3)] animate-in slide-in-from-bottom duration-300 px-7 pt-4 pb-12",
            ),
        ),
        class_name="fixed inset-0 z-[100] flex items-end justify-center",
    )


def gastos_page() -> rx.Component:
    return base_layout(
        # Header
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.hstack(
                        rx.box(
                            "account_balance_wallet",
                            class_name="material-symbols-outlined text-[#2094f3] text-3xl",
                        ),
                        rx.heading(
                            "Gastos Claros",
                            class_name="text-xl font-bold tracking-tight",
                        ),
                        spacing="2",
                        align_items="center",
                    ),
                    rx.hstack(
                        rx.box(
                            rx.button(
                                rx.box(
                                    "filter_list",
                                    class_name="material-symbols-outlined",
                                ),
                                on_click=GastoFilterState.toggle_filtros,
                                variant="ghost",
                                size="2",
                                class_name=rx.cond(
                                    GastoFilterState.filtros_activos_count > 0,
                                    "text-[#2094f3]",
                                    "text-slate-400",
                                ),
                            ),
                            rx.cond(
                                GastoFilterState.filtros_activos_count > 0,
                                rx.box(
                                    rx.text(
                                        GastoFilterState.filtros_activos_count,
                                        class_name="text-[9px] text-white font-bold",
                                    ),
                                    class_name="absolute -top-1 -right-1 size-4 bg-red-500 rounded-full flex items-center justify-center border-2 border-white dark:border-slate-900",
                                ),
                            ),
                            class_name="relative",
                        ),
                        rx.button(
                            rx.box("search", class_name="material-symbols-outlined"),
                            variant="ghost",
                            size="2",
                        ),
                        spacing="1",
                    ),
                    justify_content="space-between",
                    width="100%",
                ),
                spacing="0",
                width="100%",
            ),
            class_name="sticky top-0 z-10 bg-white dark:bg-slate-900 px-4 pt-6 pb-4 border-b border-slate-200 dark:border-slate-800",
        ),
        _active_filters_summary(),
        # Content
        rx.box(
            rx.vstack(
                rx.cond(
                    GastoState.is_loading_gastos,
                    _gastos_skeleton(),
                    rx.cond(
                        GastoState.gastos,
                        rx.vstack(
                            rx.foreach(GastoState.gastos, _gasto_item),
                            spacing="3",
                            width="100%",
                            padding="4",
                        ),
                        empty_state("receipt_long", "No hay gastos registrados"),
                    ),
                ),
                spacing="0",
                width="100%",
            ),
            class_name="flex-1 overflow-y-auto pb-32 bg-[#f5f7f8] dark:bg-[#101a22]",
        ),
        # FAB
        rx.button(
            rx.box("add", class_name="material-symbols-outlined text-3xl"),
            on_click=lambda: [
                GastoFormState.start_create(),
                GastoFormState.set_mostrar_formulario(True),
            ],
            class_name="fixed right-4 size-14 rounded-full bg-[#2094f3] shadow-lg shadow-[#2094f3]/40 text-white active:scale-95 transition-transform flex items-center justify-center z-20 sm:right-6",
            style={"bottom": "calc(env(safe-area-inset-bottom) + 6.5rem)"},
        ),
        # Modal
        rx.cond(GastoFormState.mostrar_formulario, _gasto_form()),
        rx.cond(GastoFilterState.mostrar_filtros, _filter_drawer()),
        active_page="gastos",
        on_mount=GastoState.load_page_data,
    )

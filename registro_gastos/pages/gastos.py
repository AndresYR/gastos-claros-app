import reflex as rx
from registro_gastos.models.gasto import Gasto
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.models.categoria import Categoria
from registro_gastos.state.gasto_state import GastoState

def _navbar_item(icon: str, label: str, href: str, active: bool = False) -> rx.Component:
    return rx.link(
        rx.vstack(
            rx.box(
                icon,
                class_name=f"material-symbols-outlined {'fill-1' if active else ''} text-[24px]",
            ),
            rx.text(label, class_name="text-[10px] font-medium"),
            spacing="1",
            align_items="center",
            class_name=f"py-1 {'text-[#2094f3]' if active else 'text-slate-500 dark:text-slate-400'}",
        ),
        href=href,
        class_name="flex flex-col items-center justify-center",
    )

def _gasto_item(g: Gasto) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.box(
                rx.box("receipt_long", class_name="material-symbols-outlined"),
                class_name="w-12 h-12 rounded-xl bg-[#2094f3]/10 flex items-center justify-center text-[#2094f3]",
            ),
            rx.vstack(
                rx.text(
                    rx.cond(g.descripcion, g.descripcion, "Sin descripción"),
                    class_name="font-bold text-slate-800 dark:text-slate-100 truncate"
                ),
                rx.hstack(
                    rx.text(g.forma_pago.upper(), class_name="text-[10px] bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 px-1.5 py-0.5 rounded font-medium"),
                    rx.text(g.fecha.to_string(), class_name="text-xs text-slate-400"),
                    spacing="2", align_items="center",
                ),
                spacing="0", align_items="start",
            ),
            rx.spacer(),
            rx.vstack(
                rx.text("-", "$", g.monto, class_name="font-bold text-slate-800 dark:text-slate-100"),
                rx.cond(
                    g.cantidad_cuotas > 1,
                    rx.text(g.cantidad_cuotas, " cuotas", class_name="text-[10px] text-[#2094f3] font-bold"),
                    rx.fragment()
                ),
                spacing="0", align_items="end",
            ),
            rx.menu.root(
                rx.menu.trigger(
                    rx.button(rx.box("more_vert", class_name="material-symbols-outlined text-slate-400"), variant="ghost", size="1")
                ),
                rx.menu.content(
                    rx.menu.item("Editar", on_click=lambda: [GastoState.start_edit(g.id), GastoState.set_mostrar_formulario(True)]),
                    rx.menu.separator(),
                    rx.menu.item("Eliminar", color_scheme="red", on_click=lambda: GastoState.delete(g.id)),
                ),
            ),
            spacing="3",
            align_items="center",
            width="100%",
        ),
        class_name="bg-white dark:bg-slate-900 rounded-xl p-3 shadow-sm border border-slate-100 dark:border-slate-800",
    )

def _mini_card(t: Tarjeta) -> rx.Component:
    is_selected = GastoState.tarjeta_id_form == t.id.to_string()
    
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
                    rx.box("check_circle", class_name="material-symbols-outlined text-base"),
                    rx.fragment()
                ),
                width="100%",
                align_items="center",
            ),
            rx.vstack(
                rx.text(t.nombre, class_name="text-[11px] font-bold truncate w-full leading-tight"),
                rx.text(t.banco, class_name="text-[9px] opacity-80 truncate w-full leading-tight"),
                spacing="0",
                align_items="start",
                width="100%",
            ),
            spacing="2",
            align_items="start",
            justify_content="center",
            height="100%",
        ),
        on_click=lambda: GastoState.set_tarjeta_id_form(t.id.to_string()),
        class_name=rx.cond(
            is_selected,
            "w-28 h-20 p-2.5 rounded-xl bg-[#2094f3] text-white shadow-lg shadow-[#2094f3]/30 shrink-0 cursor-pointer transition-all border-2 border-[#2094f3]",
            "w-28 h-20 p-2.5 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400 shrink-0 cursor-pointer hover:border-[#2094f3]/50 transition-all border-2 border-transparent"
        ),
    )

def _gasto_form() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.heading(
                    rx.cond(GastoState.gasto_id_editando, "Editar Gasto", "Nuevo Gasto"),
                    class_name="text-lg font-bold"
                ),
                rx.spacer(),
                rx.button(
                    rx.box("close", class_name="material-symbols-outlined text-slate-400"),
                    on_click=GastoState.toggle_formulario,
                    variant="ghost",
                    size="1",
                ),
                width="100%",
                align_items="center",
                margin_bottom="2",
            ),
            rx.form(
                rx.vstack(
                    # Monto centralizado
                    rx.vstack(
                        rx.text("MONTO", class_name="text-slate-500 text-[10px] font-bold tracking-widest"),
                        rx.hstack(
                            rx.text("$", class_name="text-3xl font-bold text-slate-400"),
                            rx.el.input(
                                placeholder="0,00",
                                value=GastoState.monto,
                                on_change=GastoState.set_monto,
                                class_name="text-4xl font-bold bg-transparent border-none focus:ring-0 text-slate-900 dark:text-slate-100 p-0 text-center w-40 outline-none",
                            ),
                            spacing="1", align_items="center",
                        ),
                        class_name="py-4 w-full border-b border-slate-100 dark:border-slate-800 mb-4", align_items="center",
                    ),
                    rx.grid(
                        rx.vstack(
                            rx.text("Fecha", class_name="text-xs font-semibold text-slate-500 mb-1"),
                            rx.el.input(
                                type="date",
                                value=GastoState.fecha,
                                on_change=GastoState.set_fecha,
                                class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                            ),
                            spacing="0", align_items="start",
                        ),
                        rx.vstack(
                            rx.text("Descripción", class_name="text-xs font-semibold text-slate-500 mb-1"),
                            rx.el.input(
                                placeholder="Ej: Supermercado",
                                value=GastoState.descripcion,
                                on_change=GastoState.set_descripcion,
                                class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                            ),
                            spacing="0", align_items="start",
                        ),
                        columns="2", spacing="3", width="100%",
                    ),
                    rx.vstack(
                        rx.text("Categoría", class_name="text-xs font-semibold text-slate-500 mb-1 mt-4"),
                        rx.select(
                            GastoState.categorias_options,
                            value=GastoState.categoria_option,
                            on_change=GastoState.set_categoria_option,
                            class_name="w-full h-11 px-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] text-sm",
                        ),
                        spacing="0", align_items="start", width="100%",
                    ),
                    rx.vstack(
                        rx.text("Método de pago", class_name="text-xs font-semibold text-slate-500 mb-1 mt-4"),
                        rx.grid(
                            rx.button(
                                "Efectivo",
                                on_click=lambda: GastoState.set_forma_pago("efectivo"),
                                class_name=rx.cond(GastoState.forma_pago == "efectivo", "bg-[#2094f3] text-white", "bg-slate-100 dark:bg-slate-800 text-slate-500"),
                                size="2", variant="surface", radius="full"
                            ),
                            rx.button(
                                "Débito",
                                on_click=lambda: GastoState.set_forma_pago("debito"),
                                class_name=rx.cond(GastoState.forma_pago == "debito", "bg-[#2094f3] text-white", "bg-slate-100 dark:bg-slate-800 text-slate-500"),
                                size="2", variant="surface", radius="full"
                            ),
                            rx.button(
                                "Crédito",
                                on_click=lambda: GastoState.set_forma_pago("credito"),
                                class_name=rx.cond(GastoState.forma_pago == "credito", "bg-[#2094f3] text-white", "bg-slate-100 dark:bg-slate-800 text-slate-500"),
                                size="2", variant="surface", radius="full"
                            ),
                            columns="3", spacing="2", width="100%",
                        ),
                        spacing="2", align_items="start", width="100%",
                    ),
                    rx.cond(
                        GastoState.forma_pago != "efectivo",
                        rx.vstack(
                            rx.text("Seleccionar Tarjeta", class_name="text-xs font-semibold text-slate-500 mb-1 mt-4"),
                            rx.box(
                                rx.hstack(
                                    rx.foreach(GastoState.tarjetas_filtradas, _mini_card),
                                    spacing="3",
                                    padding_bottom="2",
                                ),
                                class_name="w-full overflow-x-auto no-scrollbar pb-2 flex",
                            ),
                            spacing="0", align_items="start", width="100%",
                        ),
                    ),
                    rx.cond(
                        GastoState.forma_pago == "credito",
                        rx.vstack(
                            rx.text("Cuotas", class_name="text-xs font-semibold text-slate-500 mb-1 mt-4"),
                            rx.select(
                                ["1", "3", "6", "12", "18", "24"],
                                value=GastoState.cantidad_cuotas,
                                on_change=GastoState.set_cantidad_cuotas,
                                class_name="w-full h-11 px-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] text-sm",
                            ),
                            spacing="0", align_items="start", width="100%",
                        ),
                    ),
                    rx.button(
                        rx.cond(GastoState.gasto_id_editando, "Actualizar Gasto", "Guardar Gasto"),
                        on_click=GastoState.save,
                        class_name="w-full bg-[#2094f3] text-white font-bold py-4 rounded-xl shadow-lg shadow-[#2094f3]/25 mt-8 transition-all active:scale-95",
                    ),
                    spacing="0",
                    width="100%",
                ),
            ),
            width="100%",
            max_width="380px",
            padding="6",
            class_name="bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-100 dark:border-slate-800",
        ),
        class_name="fixed inset-0 z-50 flex items-center justify-center p-6 bg-slate-900/60 backdrop-blur-sm",
    )

def gastos_page() -> rx.Component:
    return rx.box(
        rx.box(
            # Header
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.hstack(
                            rx.box("account_balance_wallet", class_name="material-symbols-outlined text-[#2094f3] text-3xl"),
                            rx.heading("Gastos Claros", class_name="text-xl font-bold tracking-tight"),
                            spacing="2", align_items="center",
                        ),
                        rx.button(rx.box("search", class_name="material-symbols-outlined"), variant="ghost", size="2"),
                        justify_content="space-between", width="100%",
                    ),
                    # Selector de Tarjeta (Filtro principal)
                    rx.box(
                        rx.select(
                            GastoState.tarjetas_options,
                            placeholder="Seleccionar tarjeta...",
                            value=GastoState.tarjeta_id,
                            on_change=GastoState.set_tarjeta_id,
                            class_name="w-full mt-4 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl text-sm font-semibold",
                        ),
                        width="100%",
                    ),
                    spacing="0", width="100%",
                ),
                class_name="sticky top-0 z-10 bg-white dark:bg-slate-900 px-4 pt-6 pb-4 border-b border-slate-200 dark:border-slate-800",
            ),
            # Content
            rx.box(
                rx.vstack(
                    rx.cond(
                        GastoState.error,
                        rx.callout(GastoState.error, icon="triangle_alert", color_scheme="red", class_name="w-full mx-4"),
                    ),
                    rx.cond(
                        GastoState.success,
                        rx.callout(GastoState.success, icon="check", color_scheme="green", class_name="w-full mx-4"),
                    ),
                    rx.cond(
                        GastoState.gastos,
                        rx.vstack(
                            rx.foreach(GastoState.gastos, _gasto_item),
                            spacing="3", width="100%", padding="4",
                        ),
                        rx.vstack(
                            rx.box("receipt_long", class_name="material-symbols-outlined text-6xl text-slate-200 dark:text-slate-800 mb-2"),
                            rx.text("No hay gastos registrados para esta tarjeta", class_name="text-slate-400 text-sm"),
                            width="100%", align_items="center", padding_y="12",
                        )
                    ),
                    spacing="0", width="100%",
                ),
                class_name="flex-1 overflow-y-auto pb-32 bg-[#f5f7f8] dark:bg-[#101a22]",
            ),
            # FAB
            rx.button(
                rx.box("add", class_name="material-symbols-outlined text-3xl"),
                on_click=lambda: [GastoState.start_create(), GastoState.set_mostrar_formulario(True)],
                class_name="fixed bottom-24 right-6 size-14 rounded-full bg-[#2094f3] shadow-lg shadow-[#2094f3]/40 text-white active:scale-95 transition-transform flex items-center justify-center z-20",
            ),
            # Modal
            rx.cond(GastoState.mostrar_formulario, _gasto_form()),
            # Bottom Nav
            rx.box(
                rx.grid(
                    _navbar_item("dashboard", "Dashboard", "/"),
                    _navbar_item("receipt_long", "Gastos", "/gastos", active=True),
                    _navbar_item("credit_card", "Tarjetas", "/tarjetas"),
                    _navbar_item("category", "Categorías", "/categorias"),
                    _navbar_item("query_stats", "Reportes", "/reporte-mensual"),
                    _navbar_item("group", "Compartido", "/"),
                    columns="6",
                    align_items="center",
                    class_name="max-w-[430px] mx-auto",
                ),
                class_name="fixed bottom-0 left-0 right-0 z-50 bg-white/90 dark:bg-slate-900/90 backdrop-blur-xl border-t border-slate-200 dark:border-slate-800 px-2 pb-6 pt-2",
            ),
            class_name="relative flex h-screen w-full flex-col overflow-hidden max-w-[430px] mx-auto border-x border-slate-200 dark:border-slate-800 shadow-xl bg-white dark:bg-slate-900",
        ),
        class_name="bg-[#f5f7f8] dark:bg-[#101a22] font-display text-slate-900 dark:text-slate-100 antialiased overflow-x-hidden min-h-screen flex justify-center",
        on_mount=[GastoState.load_tarjetas, GastoState.load_categorias, GastoState.load_gastos],
    )

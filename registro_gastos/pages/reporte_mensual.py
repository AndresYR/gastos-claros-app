import reflex as rx
from registro_gastos.state.reporte_mensual_state import ReporteMensualState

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

def _report_card(title: str, value: rx.Component | str, icon: str, color_class: str) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.box(
                rx.box(icon, class_name=f"material-symbols-outlined {color_class}"),
                class_name="w-10 h-10 rounded-full bg-slate-100 dark:bg-slate-800 flex items-center justify-center",
            ),
            rx.vstack(
                rx.text(title, class_name="text-[10px] font-bold text-slate-400 uppercase tracking-widest"),
                rx.box(
                    value if isinstance(value, rx.Component) else rx.text(value),
                    class_name="text-lg font-bold text-slate-800 dark:text-slate-100"
                ),
                spacing="0", align_items="start",
            ),
            spacing="3", align_items="center",
        ),
        class_name="p-4 bg-white dark:bg-slate-900 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-800 w-full",
    )

def reporte_mensual_page() -> rx.Component:
    return rx.box(
        rx.box(
            # Header
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.heading("Reporte Mensual", class_name="text-xl font-bold tracking-tight"),
                        rx.spacer(),
                        rx.button(rx.box("share", class_name="material-symbols-outlined"), variant="ghost", size="2"),
                        width="100%", align_items="center",
                    ),
                    # Selector de Período
                    rx.hstack(
                        rx.button(
                            rx.box("chevron_left", class_name="material-symbols-outlined"),
                            on_click=ReporteMensualState.prev_month,
                            variant="ghost", size="2"
                        ),
                        rx.text(ReporteMensualState.periodo_label, class_name="text-sm font-bold uppercase tracking-widest text-[#2094f3]"),
                        rx.button(
                            rx.box("chevron_right", class_name="material-symbols-outlined"),
                            on_click=ReporteMensualState.next_month,
                            variant="ghost", size="2"
                        ),
                        justify_content="space-between", width="100%", align_items="center",
                        class_name="mt-4 bg-slate-50 dark:bg-slate-800 p-1 rounded-xl",
                    ),
                    spacing="0", width="100%",
                ),
                class_name="sticky top-0 z-10 bg-white dark:bg-slate-900 px-4 pt-6 pb-4 border-b border-slate-200 dark:border-slate-800",
            ),
            # Content
            rx.box(
                rx.vstack(
                    # Resumen General
                    rx.grid(
                        _report_card("Total Gastado", rx.text("$", ReporteMensualState.total_gastado), "payments", "text-red-500"),
                        _report_card("Cant. Gastos", rx.text(ReporteMensualState.cantidad_gastos), "receipt_long", "text-[#2094f3]"),
                        columns="1", spacing="3", width="100%", padding_x="4", padding_top="6",
                    ),
                    # Desglose por Forma de Pago
                    rx.vstack(
                        rx.text("POR FORMA DE PAGO", class_name="text-slate-400 text-[10px] font-bold tracking-widest px-4 mt-6"),
                        rx.box(
                            rx.vstack(
                                rx.foreach(
                                    ReporteMensualState.por_forma_pago,
                                    lambda item: rx.hstack(
                                        rx.text(item[0], class_name="text-sm font-medium text-slate-700 dark:text-slate-300"),
                                        rx.spacer(),
                                        rx.text("$", item[1], class_name="text-sm font-bold text-slate-900 dark:text-slate-100"),
                                        width="100%", class_name="py-2 border-b border-slate-50 dark:border-slate-800 last:border-0",
                                    )
                                ),
                                spacing="0", width="100%",
                            ),
                            class_name="mx-4 p-4 bg-white dark:bg-slate-900 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-800",
                        ),
                        align_items="start", width="100%",
                    ),
                    # Desglose por Categoría
                    rx.vstack(
                        rx.text("POR CATEGORÍA", class_name="text-slate-400 text-[10px] font-bold tracking-widest px-4 mt-6"),
                        rx.box(
                            rx.vstack(
                                rx.foreach(
                                    ReporteMensualState.por_categoria,
                                    lambda item: rx.hstack(
                                        rx.text(item[0], class_name="text-sm font-medium text-slate-700 dark:text-slate-300"),
                                        rx.spacer(),
                                        rx.text("$", item[1], class_name="text-sm font-bold text-slate-900 dark:text-slate-100"),
                                        width="100%", class_name="py-2 border-b border-slate-50 dark:border-slate-800 last:border-0",
                                    )
                                ),
                                spacing="0", width="100%",
                            ),
                            class_name="mx-4 p-4 bg-white dark:bg-slate-900 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-800",
                        ),
                        align_items="start", width="100%",
                    ),
                    spacing="0", width="100%",
                ),
                class_name="flex-1 overflow-y-auto pb-32 bg-[#f5f7f8] dark:bg-[#101a22]",
            ),
            # Bottom Nav
            rx.box(
                rx.grid(
                    _navbar_item("dashboard", "Dashboard", "/"),
                    _navbar_item("receipt_long", "Gastos", "/gastos"),
                    _navbar_item("credit_card", "Tarjetas", "/tarjetas"),
                    _navbar_item("category", "Categorías", "/categorias"),
                    _navbar_item("query_stats", "Reportes", "/reporte-mensual", active=True),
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
        on_mount=ReporteMensualState.cargar_reporte,
    )

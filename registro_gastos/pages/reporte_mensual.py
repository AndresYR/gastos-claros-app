import reflex as rx
from registro_gastos.state.reporte_mensual_state import ReporteMensualState
from registro_gastos.components.layout import base_layout
from registro_gastos.components.cards import card_container, stat_card


def _report_card(
    title: str, value: rx.Component | str, icon: str, color_class: str
) -> rx.Component:
    return card_container(
        rx.hstack(
            rx.box(
                rx.box(icon, class_name=f"material-symbols-outlined {color_class}"),
                class_name="w-10 h-10 rounded-full bg-slate-100 dark:bg-slate-800 flex items-center justify-center",
            ),
            rx.vstack(
                rx.text(
                    title,
                    class_name="text-[10px] font-bold text-slate-400 uppercase tracking-widest",
                ),
                rx.box(
                    value if isinstance(value, rx.Component) else rx.text(value),
                    class_name="text-lg font-bold text-slate-800 dark:text-slate-100",
                ),
                spacing="0",
                align_items="start",
            ),
            spacing="3",
            align_items="center",
        ),
        class_name="p-4",
    )


def _cuota_card(title: str, value: str, icon: str, color_class: str) -> rx.Component:
    return card_container(
        rx.hstack(
            rx.vstack(
                rx.text(
                    title,
                    class_name="text-[10px] font-bold text-slate-400 uppercase tracking-wider",
                ),
                rx.text(
                    value,
                    class_name="text-lg font-bold text-slate-800 dark:text-slate-100",
                ),
                spacing="0",
                align_items="start",
            ),
            rx.box(icon, class_name=f"material-symbols-outlined {color_class} text-xl"),
            spacing="2",
            align_items="center",
        ),
        class_name="p-3",
    )


def _categoria_pie_chart() -> rx.Component:
    """Renderiza el gráfico de torta para categorías usando Recharts."""
    return rx.box(
        rx.recharts.pie_chart(
            rx.recharts.pie(
                data=ReporteMensualState.categoria_segments,
                data_key="porcentaje",
                name_key="nombre",
                inner_radius="20%",
                outer_radius="80%",
                cx="50%",
                cy="50%",
            ),
            rx.recharts.tooltip(),
            rx.recharts.legend(),
            width="100%",
            height=200,
        ),
        class_name="w-full px-4 py-2",
    )


def reporte_mensual_page() -> rx.Component:
    return base_layout(
        # Header
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.heading(
                        "Reporte Mensual", class_name="text-xl font-bold tracking-tight"
                    ),
                    rx.spacer(),
                    rx.button(
                        rx.box("share", class_name="material-symbols-outlined"),
                        variant="ghost",
                        size="2",
                    ),
                    width="100%",
                    align_items="center",
                ),
                # Selector de Período
                rx.hstack(
                    rx.button(
                        rx.box("chevron_left", class_name="material-symbols-outlined"),
                        on_click=ReporteMensualState.prev_month,
                        variant="ghost",
                        size="2",
                    ),
                    rx.text(
                        ReporteMensualState.periodo_label,
                        class_name="text-sm font-bold uppercase tracking-widest text-[#2094f3]",
                    ),
                    rx.button(
                        rx.box("chevron_right", class_name="material-symbols-outlined"),
                        on_click=ReporteMensualState.next_month,
                        variant="ghost",
                        size="2",
                    ),
                    justify_content="space-between",
                    width="100%",
                    align_items="center",
                    class_name="mt-4 bg-slate-50 dark:bg-slate-800 p-1 rounded-xl",
                ),
                spacing="0",
                width="100%",
            ),
            class_name="sticky top-0 z-10 bg-white dark:bg-slate-900 px-4 pt-6 pb-4 border-b border-slate-200 dark:border-slate-800",
        ),
        # Content
        rx.box(
            rx.vstack(
                # Resumen General
                rx.grid(
                    _report_card(
                        "Total Gastado",
                        rx.text("$", ReporteMensualState.total_gastado),
                        "payments",
                        "text-red-500",
                    ),
                    _report_card(
                        "Cant. Gastos",
                        rx.text(ReporteMensualState.cantidad_gastos),
                        "receipt_long",
                        "text-[#2094f3]",
                    ),
                    columns="1",
                    spacing="3",
                    width="100%",
                    padding_x="4",
                    padding_top="6",
                ),
                # Resumen de Cuotas
                rx.vstack(
                    rx.text(
                        "RESUMEN DE CUOTAS",
                        class_name="text-slate-400 text-[10px] font-bold tracking-widest px-4 mt-6",
                    ),
                    rx.grid(
                        _cuota_card(
                            "Pagadas Este Mes",
                            ReporteMensualState.cuotas_pagadas_mes_str,
                            "check_circle",
                            "text-green-500",
                        ),
                        _cuota_card(
                            "Pendientes Totales",
                            ReporteMensualState.cuotas_pendientes_str,
                            "pending",
                            "text-amber-500",
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                        padding_x="4",
                    ),
                    align_items="start",
                    width="100%",
                ),
                # Desglose por Forma de Pago
                rx.vstack(
                    rx.text(
                        "POR FORMA DE PAGO",
                        class_name="text-slate-400 text-[10px] font-bold tracking-widest px-4 mt-6",
                    ),
                    card_container(
                        rx.vstack(
                            rx.foreach(
                                ReporteMensualState.por_forma_pago,
                                lambda item: rx.hstack(
                                    rx.text(
                                        item[0],
                                        class_name="text-sm font-medium text-slate-700 dark:text-slate-300",
                                    ),
                                    rx.spacer(),
                                    rx.text(
                                        "$",
                                        item[1],
                                        class_name="text-sm font-bold text-slate-900 dark:text-slate-100",
                                    ),
                                    width="100%",
                                    class_name="py-2 border-b border-slate-50 dark:border-slate-800 last:border-0",
                                ),
                            ),
                            spacing="0",
                            width="100%",
                        ),
                        class_name="mx-4 p-4",
                    ),
                    align_items="start",
                    width="100%",
                ),
                # Desglose por Categoría
                rx.vstack(
                    rx.text(
                        "POR CATEGORÍA",
                        class_name="text-slate-400 text-[10px] font-bold tracking-widest px-4 mt-6",
                    ),
                    card_container(
                        rx.vstack(
                            # Gráfico de torta
                            _categoria_pie_chart(),
                            # Lista de categorías
                            rx.foreach(
                                ReporteMensualState.por_categoria,
                                lambda item: rx.hstack(
                                    rx.box(
                                        class_name="w-3 h-3 rounded-full",
                                        style={"background-color": item[3]},
                                    ),
                                    rx.text(
                                        item[0],
                                        class_name="text-sm font-medium text-slate-700 dark:text-slate-300",
                                    ),
                                    rx.spacer(),
                                    rx.text(
                                        f"{item[1]} ({item[2]})",
                                        class_name="text-sm font-bold text-slate-900 dark:text-slate-100",
                                    ),
                                    width="100%",
                                    class_name="py-2 border-b border-slate-50 dark:border-slate-800 last:border-0",
                                ),
                            ),
                            spacing="0",
                            width="100%",
                        ),
                        class_name="mx-4 p-4",
                    ),
                    align_items="start",
                    width="100%",
                ),
                # Desglose por Tarjeta
                rx.vstack(
                    rx.text(
                        "POR TARJETA",
                        class_name="text-slate-400 text-[10px] font-bold tracking-widest px-4 mt-6",
                    ),
                    card_container(
                        rx.vstack(
                            rx.foreach(
                                ReporteMensualState.por_tarjeta,
                                lambda item: rx.hstack(
                                    rx.text(
                                        item[0],
                                        class_name="text-sm font-medium text-slate-700 dark:text-slate-300",
                                    ),
                                    rx.spacer(),
                                    rx.text(
                                        f"${item[1]}",
                                        class_name="text-sm font-bold text-slate-900 dark:text-slate-100",
                                    ),
                                    width="100%",
                                    class_name="py-2 border-b border-slate-50 dark:border-slate-800 last:border-0",
                                ),
                            ),
                            spacing="0",
                            width="100%",
                        ),
                        class_name="mx-4 p-4",
                    ),
                    align_items="start",
                    width="100%",
                ),
                spacing="0",
                width="100%",
            ),
            class_name="flex-1 overflow-y-auto pb-32 bg-[#f5f7f8] dark:bg-[#101a22]",
        ),
        active_page="reporte-mensual",
        on_mount=ReporteMensualState.cargar_reporte,
    )

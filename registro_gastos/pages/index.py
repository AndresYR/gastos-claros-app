# ruff: noqa: F401
import reflex as rx
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.gasto_state import GastoState
from registro_gastos.state.reporte_mensual_state import ReporteMensualState
from registro_gastos.components.layout import base_layout
from registro_gastos.components.cards import card_container, stat_card
from registro_gastos.components.feedback import (
    empty_state,
    skeleton_block,
    skeleton_list_item,
)


def _recent_gasto_item(gasto: any) -> rx.Component:
    return card_container(
        rx.hstack(
            rx.box(
                "🛒",  # Placeholder
                class_name="size-12 rounded-lg bg-emerald-50 dark:bg-emerald-950 flex items-center justify-center text-2xl",
            ),
            rx.vstack(
                rx.text(
                    rx.cond(
                        gasto.descripcion,
                        gasto.descripcion,
                        "Gasto sin descripción",
                    ),
                    class_name="text-sm font-semibold",
                ),
                rx.text(
                    gasto.fecha.to_string(),
                    class_name="text-xs text-slate-500",
                ),
                spacing="0",
                align_items="start",
                class_name="flex-1",
            ),
            rx.vstack(
                rx.text(
                    "-",
                    "$",
                    gasto.monto,
                    class_name="text-sm font-bold text-slate-900 dark:text-white",
                ),
                rx.box(
                    rx.text(
                        gasto.forma_pago,
                        class_name="text-[10px] font-bold text-emerald-700 dark:text-emerald-400",
                    ),
                    class_name="inline-block px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-900/30",
                ),
                spacing="0",
                align_items="end",
            ),
            spacing="4",
            align_items="center",
            width="100%",
        ),
        class_name="p-3",
    )


def _hero_skeleton() -> rx.Component:
    return rx.box(
        rx.vstack(
            skeleton_block(class_name="h-4 w-24"),
            skeleton_block(class_name="h-10 w-40"),
            skeleton_block(class_name="h-4 w-28"),
            spacing="3",
            align_items="start",
        ),
        class_name="rounded-2xl bg-[#2094f3] p-6 shadow-xl shadow-[#2094f3]/20 w-full",
    )


def _stat_card_skeleton() -> rx.Component:
    return card_container(
        rx.vstack(
            skeleton_block(class_name="h-3 w-16"),
            skeleton_block(class_name="h-5 w-14"),
            spacing="2",
            align_items="start",
        ),
        class_name="p-3",
    )


def _category_summary_skeleton() -> rx.Component:
    return card_container(
        rx.vstack(
            skeleton_block(class_name="h-5 w-40 mb-4"),
            rx.hstack(
                skeleton_block(class_name="size-32 rounded-full"),
                rx.vstack(
                    skeleton_block(class_name="h-4 w-full"),
                    skeleton_block(class_name="h-4 w-5/6"),
                    skeleton_block(class_name="h-4 w-2/3"),
                    spacing="3",
                    align_items="start",
                    class_name="flex-1",
                ),
                spacing="6",
                align_items="center",
                width="100%",
            ),
            align_items="start",
            width="100%",
        ),
        class_name="p-5",
    )


def _recent_gastos_skeleton() -> rx.Component:
    return rx.vstack(
        skeleton_list_item(),
        skeleton_list_item(),
        skeleton_list_item(),
        spacing="3",
        width="100%",
    )


def index_page() -> rx.Component:
    return base_layout(
        # Header
        rx.box(
            rx.hstack(
                rx.hstack(
                    rx.box(
                        rx.image(
                            src="/favicon.ico",
                            class_name="w-full h-full object-cover",
                        ),
                        class_name="size-10 rounded-full bg-[#2094f3]/10 flex items-center justify-center border border-[#2094f3]/20 overflow-hidden",
                    ),
                    rx.vstack(
                        rx.heading(
                            "Gastos Claros",
                            class_name="text-lg font-bold leading-tight",
                        ),
                        rx.text(
                            "Hola, ¡buen día!",
                            class_name="text-xs text-slate-500 dark:text-slate-400",
                        ),
                        spacing="0",
                        align_items="start",
                    ),
                    spacing="3",
                ),
                rx.hstack(
                    rx.button(
                        rx.box(
                            "notifications",
                            class_name="material-symbols-outlined text-slate-700 dark:text-slate-300",
                        ),
                        class_name="size-10 flex items-center justify-center rounded-full bg-white dark:bg-slate-800 shadow-sm border border-slate-200 dark:border-slate-700",
                    ),
                    rx.button(
                        rx.box(
                            "logout",
                            class_name="material-symbols-outlined text-red-500",
                        ),
                        on_click=AuthState.toggle_confirmacion_logout,
                        class_name="size-10 flex items-center justify-center rounded-full bg-white dark:bg-slate-800 shadow-sm border border-slate-200 dark:border-slate-700",
                    ),
                    spacing="2",
                ),
                justify_content="space-between",
                align_items="center",
                width="100%",
            ),
            class_name="sticky top-0 z-20 bg-[#f5f7f8]/80 dark:bg-[#101a22]/80 backdrop-blur-md px-4 py-4 border-b border-[#2094f3]/10",
        ),
        # Main Content
        rx.box(
            rx.vstack(
                # Hero Card (Total Mes)
                rx.cond(
                    ReporteMensualState.is_loading,
                    _hero_skeleton(),
                    rx.box(
                        rx.vstack(
                            rx.hstack(
                                rx.box(
                                    "calendar_today",
                                    class_name="material-symbols-outlined text-sm",
                                ),
                                rx.text(
                                    "Mes actual",
                                    class_name="text-xs font-semibold uppercase tracking-wider",
                                ),
                                spacing="2",
                                align_items="center",
                            ),
                            rx.vstack(
                                rx.text(
                                    "$",
                                    ReporteMensualState.total_gastado,
                                    class_name="text-4xl font-bold",
                                ),
                                rx.text(
                                    "Total del Mes", class_name="text-sm opacity-80"
                                ),
                                spacing="0",
                                align_items="start",
                            ),
                            spacing="3",
                            align_items="start",
                        ),
                        class_name="rounded-2xl bg-[#2094f3] text-white p-6 shadow-xl shadow-[#2094f3]/20 w-full",
                    ),
                ),
                # Stats Grid
                rx.grid(
                    rx.cond(
                        ReporteMensualState.is_loading,
                        _stat_card_skeleton(),
                        stat_card("credit_card", "Cuotas", "$0.00", "text-orange-500"),
                    ),
                    rx.cond(
                        ReporteMensualState.is_loading,
                        _stat_card_skeleton(),
                        stat_card(
                            "payments",
                            "Efectivo",
                            rx.foreach(
                                ReporteMensualState.por_forma_pago,
                                lambda fp: rx.cond(
                                    fp[0] == "Efectivo",
                                    rx.text("$", fp[1]),
                                    rx.fragment(),
                                ),
                            ),
                            "text-emerald-500",
                        ),
                    ),
                    rx.cond(
                        ReporteMensualState.is_loading,
                        _stat_card_skeleton(),
                        stat_card(
                            "account_balance_wallet",
                            "Crédito",
                            rx.foreach(
                                ReporteMensualState.por_forma_pago,
                                lambda fp: rx.cond(
                                    fp[0] == "Credito",
                                    rx.text("$", fp[1]),
                                    rx.fragment(),
                                ),
                            ),
                            "text-blue-400",
                        ),
                    ),
                    columns="3",
                    spacing="2",
                    width="100%",
                ),
                # Gastos por Categoría
                rx.cond(
                    ReporteMensualState.is_loading,
                    _category_summary_skeleton(),
                    card_container(
                        rx.vstack(
                            rx.heading(
                                "Gastos por Categoría",
                                class_name="text-base font-bold mb-4",
                            ),
                            rx.cond(
                                ReporteMensualState.por_categoria,
                                rx.hstack(
                                    rx.box(
                                        rx.el.svg(
                                            rx.el.circle(
                                                cx="50",
                                                cy="50",
                                                r="40",
                                                fill="transparent",
                                                stroke_width="12",
                                                class_name="text-slate-100 dark:text-slate-800",
                                                stroke="currentColor",
                                            ),
                                            rx.foreach(
                                                ReporteMensualState.categoria_segments,
                                                lambda segment: rx.el.circle(
                                                    cx="50",
                                                    cy="50",
                                                    r="40",
                                                    fill="transparent",
                                                    stroke_width="12",
                                                    stroke=segment["color"],
                                                    stroke_dasharray=segment[
                                                        "stroke_dasharray"
                                                    ],
                                                    stroke_dashoffset=segment[
                                                        "stroke_dashoffset"
                                                    ],
                                                ),
                                            ),
                                            view_box="0 0 100 100",
                                            class_name="size-full -rotate-90 transform",
                                        ),
                                        rx.vstack(
                                            rx.text(
                                                "Total",
                                                class_name="text-xs text-slate-500 leading-none",
                                            ),
                                            rx.text(
                                                "100%",
                                                class_name="text-sm font-bold leading-tight",
                                            ),
                                            spacing="0",
                                            align_items="center",
                                            justify_content="center",
                                            class_name="absolute inset-0",
                                        ),
                                        class_name="relative size-32 flex items-center justify-center",
                                    ),
                                    rx.vstack(
                                        rx.foreach(
                                            ReporteMensualState.por_categoria,
                                            lambda cat: rx.hstack(
                                                rx.hstack(
                                                    rx.box(
                                                        background_color=cat[3],
                                                        class_name="size-2 rounded-full",
                                                    ),
                                                    rx.text(
                                                        cat[0],
                                                        class_name="text-xs font-medium",
                                                    ),
                                                    spacing="2",
                                                    align_items="center",
                                                ),
                                                rx.spacer(),
                                                rx.text(
                                                    cat[2],
                                                    class_name="text-xs text-slate-500",
                                                ),
                                                width="100%",
                                            ),
                                        ),
                                        spacing="2",
                                        class_name="flex-1",
                                    ),
                                    spacing="6",
                                    align_items="center",
                                    width="100%",
                                ),
                                empty_state(
                                    "pie_chart", "Sin gastos para mostrar este mes"
                                ),
                            ),
                            align_items="start",
                        ),
                        class_name="p-5",
                    ),
                ),
                # Gastos Recientes
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            rx.heading(
                                "Gastos Recientes", class_name="text-base font-bold"
                            ),
                            rx.spacer(),
                            rx.link(
                                rx.text(
                                    "Ver todos",
                                    class_name="text-sm text-[#2094f3] font-bold hover:underline",
                                ),
                                href="/gastos",
                            ),
                            width="100%",
                            align_items="center",
                            class_name="mb-4",
                        ),
                        rx.cond(
                            GastoState.is_loading_recientes,
                            _recent_gastos_skeleton(),
                            rx.cond(
                                GastoState.gastos,
                                rx.vstack(
                                    rx.foreach(GastoState.gastos, _recent_gasto_item),
                                    spacing="3",
                                    width="100%",
                                ),
                                empty_state(
                                    "receipt_long",
                                    "Todavía no registraste gastos recientes",
                                ),
                            ),
                        ),
                        align_items="start",
                        width="100%",
                    ),
                    class_name="mb-8 w-full",
                ),
                spacing="4",
                width="100%",
                padding_y="4",
                padding_x="4",
            ),
            width="100%",
        ),
        # Floating Action Button
        rx.button(
            rx.hstack(
                rx.box("add", class_name="material-symbols-outlined text-2xl"),
                rx.text(
                    "Agregar Gasto",
                    class_name="font-bold text-sm tracking-wide uppercase",
                ),
                spacing="2",
                align_items="center",
            ),
            on_click=rx.redirect("/gastos"),
            class_name="fixed bottom-24 right-6 z-30 px-6 py-4 rounded-full bg-[#2094f3] shadow-2xl shadow-[#2094f3]/40 text-white active:scale-95 transition-transform",
        ),
        active_page="index",
        on_mount=[ReporteMensualState.cargar_reporte, GastoState.load_recientes],
    )

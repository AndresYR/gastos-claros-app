import reflex as rx

from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.gasto_state import GastoState
from registro_gastos.state.reporte_mensual_state import ReporteMensualState


def _navbar_item(
    icon: str, label: str, href: str, active: bool = False
) -> rx.Component:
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


def _stat_card(
    icon: str, label: str, value: rx.Component | str, color_class: str
) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.box(
                    icon,
                    class_name=f"material-symbols-outlined text-[16px] {color_class}",
                ),
                rx.text(
                    label,
                    class_name=f"text-[9px] font-bold uppercase tracking-tight {color_class}",
                ),
                spacing="1",
                align_items="center",
            ),
            rx.box(
                value if isinstance(value, rx.Component) else rx.text(value),
                class_name="text-sm font-bold truncate",
            ),
            spacing="1",
            align_items="start",
        ),
        class_name="flex flex-col gap-1 rounded-xl bg-white dark:bg-slate-900 p-3 shadow-sm border border-slate-100 dark:border-slate-800",
    )


def _recent_gasto_item(gasto: any) -> rx.Component:
    return rx.box(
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
        class_name="bg-white dark:bg-slate-900 rounded-xl p-3 shadow-sm border border-slate-100 dark:border-slate-800 w-full",
    )


def _logout_confirmation_modal() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.vstack(
                rx.box(
                    rx.box(
                        "logout",
                        class_name="material-symbols-outlined text-red-500 text-4xl",
                    ),
                    class_name="size-16 rounded-full bg-red-50 dark:bg-red-950/30 flex items-center justify-center mb-4",
                ),
                rx.heading(
                    "¿Cerrar Sesión?",
                    class_name="text-xl font-bold text-slate-900 dark:text-white",
                ),
                rx.text(
                    "¿Estás seguro que quieres salir de tu cuenta?",
                    class_name="text-sm text-slate-500 dark:text-slate-400 text-center",
                ),
                align_items="center",
                spacing="2",
            ),
            rx.hstack(
                rx.button(
                    "Cancelar",
                    on_click=AuthState.toggle_confirmacion_logout,
                    variant="ghost",
                    class_name="flex-1 py-3 text-slate-600 dark:text-slate-400 font-semibold hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl",
                ),
                rx.button(
                    "Sí, salir",
                    on_click=AuthState.logout,
                    class_name="flex-1 py-3 bg-red-500 hover:bg-red-600 text-white font-bold rounded-xl shadow-lg shadow-red-500/20 transition-all",
                ),
                width="100%",
                spacing="3",
                padding_top="6",
            ),
            width="100%",
            max_width="340px",
            padding="6",
            class_name="bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-100 dark:border-slate-800",
        ),
        class_name="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-slate-900/60 backdrop-blur-sm",
    )


def index_page() -> rx.Component:
    return rx.box(
        rx.box(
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
                    # Stats Grid
                    rx.grid(
                        _stat_card("credit_card", "Cuotas", "$0.00", "text-orange-500"),
                        _stat_card(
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
                        _stat_card(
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
                        columns="3",
                        spacing="2",
                        width="100%",
                    ),
                    # Gastos por Categoría
                    rx.box(
                        rx.vstack(
                            rx.heading(
                                "Gastos por Categoría",
                                class_name="text-base font-bold mb-4",
                            ),
                            rx.hstack(
                                # Donut Chart SVG
                                rx.box(
                                    rx.html(
                                        """
                                        <svg class="size-full -rotate-90 transform" viewBox="0 0 100 100">
                                            <circle class="text-slate-100 dark:text-slate-800" cx="50" cy="50" fill="transparent" r="40" stroke="currentColor" stroke-width="12"></circle>
                                            <circle class="text-[#2094f3]" cx="50" cy="50" fill="transparent" r="40" stroke="currentColor" stroke-dasharray="251.2" stroke-dashoffset="62.8" stroke-width="12"></circle>
                                        </svg>
                                        """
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
                                # Legend
                                rx.vstack(
                                    rx.foreach(
                                        ReporteMensualState.por_categoria,
                                        lambda cat: rx.hstack(
                                            rx.hstack(
                                                rx.box(
                                                    class_name="size-2 rounded-full bg-[#2094f3]"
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
                                                cat[1],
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
                            align_items="start",
                        ),
                        class_name="bg-white dark:bg-slate-900 rounded-xl p-5 shadow-sm border border-slate-100 dark:border-slate-800 w-full",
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
                            rx.vstack(
                                rx.foreach(GastoState.gastos, _recent_gasto_item),
                                spacing="3",
                                width="100%",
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
            # Confirmation Modal
            rx.cond(
                AuthState.mostrando_confirmacion_logout, _logout_confirmation_modal()
            ),
            # Bottom Navigation
            rx.box(
                rx.grid(
                    _navbar_item("dashboard", "Dashboard", "/", active=True),
                    _navbar_item("receipt_long", "Gastos", "/gastos"),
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
            class_name="relative mx-auto max-w-[430px] min-h-screen bg-[#f5f7f8] dark:bg-[#101a22] flex flex-col pb-32 w-full",
        ),
        class_name="bg-[#f5f7f8] dark:bg-[#101a22] font-display text-slate-900 dark:text-slate-100 antialiased overflow-x-hidden min-h-screen flex justify-center",
        on_mount=[ReporteMensualState.cargar_reporte, GastoState.load_recientes],
    )

import reflex as rx


NAV_ITEMS = [
    ("index", "home", "Inicio", "/"),
    ("gastos", "receipt_long", "Gastos", "/gastos"),
    ("tarjetas", "credit_card", "Tarjetas", "/tarjetas"),
    ("categorias", "category", "Categorías", "/categorias"),
    ("reporte-mensual", "query_stats", "Reportes", "/reporte-mensual"),
    ("compartido", "group", "Compartido", "/compartido"),
]


def navbar_item(icon: str, label: str, href: str, active: bool = False) -> rx.Component:
    """Un item individual de la barra de navegación inferior."""
    active_classes = (
        "bg-[#2094f3]/10 text-[#2094f3] shadow-sm shadow-[#2094f3]/10 "
        "dark:bg-[#2094f3]/20 dark:text-[#7cc4ff]"
    )
    inactive_classes = "text-slate-500 dark:text-slate-400"

    return rx.link(
        rx.vstack(
            rx.box(
                icon,
                class_name=(
                    f"material-symbols-outlined text-[22px] "
                    f"{'fill-1' if active else ''}"
                ),
            ),
            rx.text(
                label,
                class_name="text-[11px] font-semibold leading-none whitespace-nowrap",
            ),
            spacing="1",
            align_items="center",
            class_name=(
                "min-w-[76px] rounded-2xl px-3 py-2.5 transition-all shrink-0 "
                f"{active_classes if active else inactive_classes}"
            ),
        ),
        href=href,
        class_name="flex items-center justify-center rounded-2xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#2094f3]/40",
    )


def bottom_navbar(active_page: str = "") -> rx.Component:
    """Barra inferior mobile-first con mejor soporte para pantallas chicas y safe area."""
    return rx.box(
        rx.box(
            rx.hstack(
                *[
                    navbar_item(icon, label, href, active=(active_page == page_key))
                    for page_key, icon, label, href in NAV_ITEMS
                ],
                spacing="2",
                align_items="center",
                class_name="overflow-x-auto px-1 scrollbar-none",
            ),
            class_name=(
                "mx-auto flex max-w-[430px] rounded-[28px] border border-white/70 "
                "bg-white/95 px-2 py-2 shadow-[0_-8px_30px_rgba(15,23,42,0.12)] "
                "backdrop-blur-xl dark:border-slate-700/70 dark:bg-slate-900/95"
            ),
        ),
        class_name="fixed bottom-0 left-0 right-0 z-50 px-3 pt-3",
        style={"padding_bottom": "calc(env(safe-area-inset-bottom) + 0.75rem)"},
    )

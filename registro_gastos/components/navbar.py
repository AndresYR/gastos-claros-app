import reflex as rx

def navbar_item(icon: str, label: str, href: str, active: bool = False) -> rx.Component:
    """Un item individual de la barra de navegación inferior."""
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

def bottom_navbar(active_page: str = "") -> rx.Component:
    """La barra de navegación inferior completa."""
    return rx.box(
        rx.grid(
            navbar_item("dashboard", "Dashboard", "/", active=(active_page == "index")),
            navbar_item("receipt_long", "Gastos", "/gastos", active=(active_page == "gastos")),
            navbar_item("credit_card", "Tarjetas", "/tarjetas", active=(active_page == "tarjetas")),
            navbar_item("category", "Categorías", "/categorias", active=(active_page == "categorias")),
            navbar_item("query_stats", "Reportes", "/reporte-mensual", active=(active_page == "reporte-mensual")),
            navbar_item("group", "Compartido", "/compartido", active=(active_page == "compartido")),
            columns="6",
            align_items="center",
            class_name="max-w-[430px] mx-auto",
        ),
        class_name="fixed bottom-0 left-0 right-0 z-50 bg-white/90 dark:bg-slate-900/90 backdrop-blur-xl border-t border-slate-200 dark:border-slate-800 px-2 pb-6 pt-2",
    )

import reflex as rx
from registro_gastos.models.categoria import Categoria
from registro_gastos.state.categoria_state import CategoriaState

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

def _categoria_card(c: Categoria) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.box(
                c.icono,
                class_name="flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-lg",
                style={"background_color": f"{c.color}20"},
            ),
            rx.vstack(
                rx.text(c.nombre, class_name="text-slate-800 dark:text-slate-200 text-sm font-semibold"),
                rx.cond(
                    c.es_predefinida,
                    rx.text("Predefinida", class_name="text-[10px] text-slate-400 font-medium"),
                    rx.fragment()
                ),
                spacing="0", align_items="start",
            ),
            rx.spacer(),
            rx.cond(
                ~c.es_predefinida,
                rx.hstack(
                    rx.button(
                        rx.box("edit", class_name="material-symbols-outlined text-sm"),
                        on_click=lambda: [CategoriaState.start_edit(c.id), CategoriaState.set_mostrar_formulario(True)],
                        variant="ghost", size="1", color_scheme="gray"
                    ),
                    rx.button(
                        rx.box("delete", class_name="material-symbols-outlined text-sm"),
                        on_click=lambda: CategoriaState.delete(c.id),
                        variant="ghost", size="1", color_scheme="red"
                    ),
                    spacing="1",
                ),
                rx.fragment()
            ),
            spacing="3",
            align_items="center",
            width="100%",
        ),
        class_name="p-3 rounded-xl bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 shadow-sm",
    )

def _categoria_form() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.heading(
                    rx.cond(CategoriaState.categoria_id_editando, "Editar Categoría", "Nueva Categoría"),
                    class_name="text-lg font-bold"
                ),
                rx.spacer(),
                rx.button(
                    rx.box("close", class_name="material-symbols-outlined text-slate-400"),
                    on_click=CategoriaState.toggle_formulario,
                    variant="ghost",
                    size="1",
                ),
                width="100%",
                align_items="center",
                margin_bottom="4",
            ),
            rx.vstack(
                rx.vstack(
                    rx.text("Nombre de la categoría", class_name="text-xs font-semibold text-slate-500 mb-1"),
                    rx.el.input(
                        placeholder="Ej: Netflix, Gym...",
                        value=CategoriaState.nombre,
                        on_change=CategoriaState.set_nombre,
                        class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                    ),
                    width="100%", spacing="0", align_items="start",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Icono (Emoji)", class_name="text-xs font-semibold text-slate-500 mb-1"),
                        rx.el.input(
                            placeholder="✨",
                            value=CategoriaState.icono,
                            on_change=CategoriaState.set_icono,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-center text-lg text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                        ),
                        spacing="0", align_items="start",
                    ),
                    rx.vstack(
                        rx.text("Color", class_name="text-xs font-semibold text-slate-500 mb-1"),
                        rx.el.input(
                            type="color",
                            value=CategoriaState.color,
                            on_change=CategoriaState.set_color,
                            class_name="w-full h-[46px] p-1 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 cursor-pointer",
                        ),
                        spacing="0", align_items="start",
                    ),
                    columns="2", spacing="3", width="100%", class_name="mt-4",
                ),
                rx.button(
                    rx.cond(CategoriaState.categoria_id_editando, "Actualizar", "Guardar Categoría"),
                    on_click=CategoriaState.save,
                    class_name="w-full bg-[#2094f3] text-white font-bold py-4 rounded-xl shadow-lg shadow-[#2094f3]/25 mt-8 transition-all active:scale-95",
                ),
                width="100%",
                spacing="0",
            ),
            width="100%",
            max_width="380px",
            padding="6",
            class_name="bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-100 dark:border-slate-800",
        ),
        class_name="fixed inset-0 z-50 flex items-center justify-center p-6 bg-slate-900/60 backdrop-blur-sm",
    )

def categorias_page() -> rx.Component:
    return rx.box(
        rx.box(
            # Header
            rx.box(
                rx.hstack(
                    rx.link(
                        rx.box("arrow_back_ios", class_name="material-symbols-outlined text-[#2094f3]"),
                        href="/",
                        class_name="size-10 flex items-center justify-center"
                    ),
                    rx.heading("Categorías", class_name="text-slate-900 dark:text-slate-100 text-lg font-bold flex-1 text-center"),
                    rx.box(
                        rx.button(
                            rx.box("add", class_name="material-symbols-outlined"),
                            on_click=lambda: [CategoriaState.start_create(), CategoriaState.set_mostrar_formulario(True)],
                            class_name="flex items-center justify-center rounded-full h-10 w-10 bg-[#2094f3] text-white shadow-lg shadow-[#2094f3]/30"
                        ),
                        class_name="size-10 flex items-center justify-end"
                    ),
                    width="100%",
                    align_items="center",
                ),
                class_name="sticky top-0 z-10 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md px-4 py-4 border-b border-slate-100 dark:border-slate-800",
            ),
            # Content
            rx.box(
                rx.vstack(
                    rx.cond(
                        CategoriaState.error,
                        rx.callout(CategoriaState.error, icon="triangle_alert", color_scheme="red", class_name="w-full mx-4"),
                    ),
                    rx.cond(
                        CategoriaState.success,
                        rx.callout(CategoriaState.success, icon="check", color_scheme="green", class_name="w-full mx-4"),
                    ),
                    # Predefined
                    rx.box(
                        rx.hstack(
                            rx.text("PREDEFINIDAS", class_name="text-slate-900 dark:text-slate-100 text-sm font-bold uppercase tracking-wider"),
                            rx.spacer(),
                            rx.text("Solo lectura", class_name="text-xs text-slate-400 font-medium"),
                            width="100%", margin_bottom="4",
                        ),
                        rx.grid(
                            rx.foreach(
                                CategoriaState.categorias,
                                lambda c: rx.cond(c.es_predefinida, _categoria_card(c), rx.fragment())
                            ),
                            columns="1",
                            spacing="3",
                            width="100%",
                        ),
                        class_name="px-4 pt-6 w-full",
                    ),
                    # My Categories
                    rx.box(
                        rx.hstack(
                            rx.text("MIS CATEGORÍAS", class_name="text-slate-900 dark:text-slate-100 text-sm font-bold uppercase tracking-wider"),
                            rx.spacer(),
                            width="100%", margin_bottom="4",
                        ),
                        rx.grid(
                            rx.foreach(
                                CategoriaState.categorias,
                                lambda c: rx.cond(~c.es_predefinida, _categoria_card(c), rx.fragment())
                            ),
                            rx.button(
                                rx.hstack(
                                    rx.box("add_circle", class_name="material-symbols-outlined text-[#2094f3]"),
                                    rx.text("Nueva", class_name="text-slate-400 text-sm font-medium"),
                                    spacing="2", align_items="center"
                                ),
                                on_click=lambda: [CategoriaState.start_create(), CategoriaState.set_mostrar_formulario(True)],
                                class_name="flex items-center justify-center p-3 rounded-xl border-2 border-dashed border-slate-200 dark:border-slate-700 hover:border-[#2094f3] transition-colors bg-transparent h-full",
                            ),
                            columns="1",
                            spacing="3",
                            width="100%",
                        ),
                        class_name="px-4 pt-8 w-full",
                    ),
                    spacing="0",
                    width="100%",
                ),
                class_name="flex-1 overflow-y-auto pb-32 bg-white dark:bg-slate-900",
            ),
            # Modal
            rx.cond(CategoriaState.mostrar_formulario, _categoria_form()),
            # Bottom Nav
            rx.box(
                rx.grid(
                    _navbar_item("dashboard", "Dashboard", "/"),
                    _navbar_item("receipt_long", "Gastos", "/gastos"),
                    _navbar_item("credit_card", "Tarjetas", "/tarjetas"),
                    _navbar_item("category", "Categorías", "/categorias", active=True),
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
        on_mount=CategoriaState.load_categorias,
    )

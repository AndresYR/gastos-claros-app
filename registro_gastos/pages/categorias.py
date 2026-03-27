import reflex as rx
from registro_gastos.models.categoria import Categoria
from registro_gastos.state.categoria_state import CategoriaState
from registro_gastos.components.layout import base_layout
from registro_gastos.components.cards import card_container
from registro_gastos.components.modals import modal_overlay, modal_header
from registro_gastos.components.feedback import status_message
from registro_gastos.components.emoji_picker import emoji_picker

def _categoria_card(c: Categoria) -> rx.Component:
    return card_container(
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
        class_name="p-3"
    )

def _categoria_form() -> rx.Component:
    return modal_overlay(
        rx.vstack(
            modal_header(
                rx.cond(CategoriaState.categoria_id_editando, "Editar Categoría", "Nueva Categoría"),
                on_close=CategoriaState.toggle_formulario
            ),
            # Preview Section - More space from header
            rx.center(
                rx.vstack(
                    rx.box(
                        rx.cond(
                            CategoriaState.icono,
                            rx.text(CategoriaState.icono, class_name="text-4xl"),
                            rx.box("category", class_name="material-symbols-outlined text-4xl text-slate-400"),
                        ),
                        class_name="flex h-20 w-20 items-center justify-center rounded-full transition-all duration-300 shadow-inner",
                        style={"background_color": f"{CategoriaState.color}25", "border": f"2px solid {CategoriaState.color}"},
                    ),
                    rx.text(
                        rx.cond(CategoriaState.nombre, CategoriaState.nombre, "Vista previa"),
                        class_name="text-sm font-bold text-slate-600 dark:text-slate-400 mt-2"
                    ),
                    align_items="center",
                    class_name="mb-8 mt-2"
                ),
                width="100%",
            ),
            
            # Form Content - Spaced properly
            rx.vstack(
                # Field: Name
                rx.vstack(
                    rx.text("Nombre de la categoría", class_name="text-xs font-semibold text-slate-500 mb-2 ml-1"),
                    rx.el.input(
                        placeholder="Ej: Netflix, Gym...",
                        value=CategoriaState.nombre,
                        on_change=CategoriaState.set_nombre,
                        class_name="w-full px-4 py-3.5 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                    ),
                    width="100%", spacing="0", align_items="start",
                ),
                
                # Fields: Icon & Color (Fixed Grid)
                rx.grid(
                    rx.vstack(
                        rx.text("Icono", class_name="text-xs font-semibold text-slate-500 mb-2 ml-1"),
                        rx.popover.root(
                            rx.popover.trigger(
                                rx.button(
                                    rx.cond(
                                        CategoriaState.icono,
                                        rx.text(CategoriaState.icono, class_name="text-2xl"),
                                        rx.box("add_reaction", class_name="material-symbols-outlined text-slate-400 text-2xl"),
                                    ),
                                    variant="ghost",
                                    class_name="w-full h-[52px] flex items-center justify-center bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-700 transition-all",
                                ),
                            ),
                            rx.popover.content(
                                rx.box(
                                    emoji_picker(
                                        on_emoji_click=CategoriaState.seleccionar_emoji,
                                        theme="auto",
                                        width="100%",
                                        height="350px",
                                    ),
                                    class_name="p-0 border-none",
                                ),
                                align="center",
                                side="bottom",
                                class_name="bg-transparent border-none shadow-none p-0",
                            ),
                            open=CategoriaState.selector_emoji_abierto,
                            on_open_change=CategoriaState.set_selector_emoji_abierto,
                        ),
                        spacing="0", align_items="start", width="100%",
                    ),
                    rx.vstack(
                        rx.text("Color", class_name="text-xs font-semibold text-slate-500 mb-2 ml-1"),
                        rx.el.input(
                            type="color",
                            value=CategoriaState.color,
                            on_change=CategoriaState.set_color,
                            class_name="w-full h-[52px] p-1.5 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 cursor-pointer overflow-hidden",
                        ),
                        spacing="0", align_items="start", width="100%",
                    ),
                    columns="2", spacing="4", width="100%", class_name="mt-6",
                ),
                
                # Field: Palette
                rx.vstack(
                    rx.text("Paleta sugerida", class_name="text-xs font-semibold text-slate-500 mt-6 mb-3 ml-1"),
                    rx.flex(
                        rx.foreach(
                            CategoriaState.colores_preset,
                            lambda c: rx.box(
                                on_click=lambda: CategoriaState.set_color(c),
                                class_name="h-9 w-9 rounded-full cursor-pointer transition-all hover:scale-110 active:scale-90",
                                style={
                                    "background_color": c,
                                    "border": rx.cond(CategoriaState.color == c, "2px solid white", "none"),
                                    "box_shadow": rx.cond(CategoriaState.color == c, "0 0 0 2px #2094f3", "none")
                                },
                            )
                        ),
                        wrap="wrap",
                        spacing="3",
                        justify_content="center",
                    ),
                    width="100%",
                    align_items="start",
                ),

                # Action Button
                rx.button(
                    rx.cond(CategoriaState.categoria_id_editando, "Actualizar", "Guardar Categoría"),
                    on_click=CategoriaState.save,
                    class_name="w-full bg-[#2094f3] text-white font-bold py-4.5 rounded-xl shadow-lg shadow-[#2094f3]/25 mt-10 transition-all active:scale-[0.98]",
                ),
                width="100%",
                spacing="0",
            ),
            width="100%",
            spacing="0",
        ),
        on_close=CategoriaState.toggle_formulario
    )

def categorias_page() -> rx.Component:
    return base_layout(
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
                rx.box(
                    status_message(CategoriaState.error, CategoriaState.success),
                    padding_x="4", width="100%", padding_top="4"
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
        active_page="categorias",
        on_mount=CategoriaState.load_categorias,
    )

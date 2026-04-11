import reflex as rx
from registro_gastos.models.categoria import Categoria
from registro_gastos.state.categoria_state import CategoriaState
from registro_gastos.components.layout import base_layout
from registro_gastos.components.cards import card_container
from registro_gastos.components.feedback import empty_state, skeleton_list_item
from registro_gastos.components.modals import modal_overlay, modal_header
# status_message removed - using toast notifications instead


def _categoria_card(c: Categoria) -> rx.Component:
    return card_container(
        rx.hstack(
            rx.box(
                c.icono,
                class_name=rx.cond(
                    c.es_predefinida,
                    "flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-lg",
                    "flex h-11 min-w-11 shrink-0 items-center justify-center rounded-2xl px-2 text-[11px] font-black tracking-[0.18em] text-white shadow-md",
                ),
                style=rx.cond(
                    c.es_predefinida,
                    {"background_color": f"{c.color}20"},
                    {
                        "background": f"linear-gradient(135deg, {c.color}, {c.color}CC)",
                    },
                ),
            ),
            rx.vstack(
                rx.text(
                    c.nombre,
                    class_name="text-slate-800 dark:text-slate-200 text-sm font-semibold",
                ),
                rx.cond(
                    c.es_predefinida,
                    rx.text(
                        "Predefinida",
                        class_name="text-[10px] text-slate-400 font-medium",
                    ),
                    rx.text(
                        "Personalizada",
                        class_name="text-[10px] text-slate-400 font-medium",
                    ),
                ),
                spacing="0",
                align_items="start",
            ),
            rx.spacer(),
            rx.cond(
                ~c.es_predefinida,
                rx.hstack(
                    rx.button(
                        rx.box("edit", class_name="material-symbols-outlined text-sm"),
                        on_click=lambda: [
                            CategoriaState.start_edit(c.id),
                            CategoriaState.set_mostrar_formulario(True),
                        ],
                        variant="ghost",
                        size="1",
                        color_scheme="gray",
                    ),
                    rx.button(
                        rx.box(
                            "delete", class_name="material-symbols-outlined text-sm"
                        ),
                        on_click=lambda: CategoriaState.delete(c.id),
                        variant="ghost",
                        size="1",
                        color_scheme="red",
                    ),
                    spacing="1",
                ),
                rx.fragment(),
            ),
            spacing="3",
            align_items="center",
            width="100%",
        ),
        class_name="p-3",
    )


def _categorias_skeleton() -> rx.Component:
    return rx.grid(
        skeleton_list_item(),
        skeleton_list_item(),
        skeleton_list_item(),
        columns="1",
        spacing="3",
        width="100%",
    )


def _categoria_form() -> rx.Component:
    return modal_overlay(
        rx.vstack(
            modal_header(
                rx.cond(
                    CategoriaState.categoria_id_editando,
                    "Editar Categoría",
                    "Nueva Categoría",
                ),
                on_close=CategoriaState.toggle_formulario,
            ),
            rx.vstack(
                rx.vstack(
                    rx.text(
                        "Nombre de la categoría",
                        class_name="text-xs font-semibold text-slate-500 mb-1",
                    ),
                    rx.el.input(
                        placeholder="Ej: Netflix, Gym...",
                        value=CategoriaState.nombre,
                        on_change=CategoriaState.set_nombre,
                        class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                    ),
                    width="100%",
                    spacing="0",
                    align_items="start",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text(
                            "Identificador",
                            class_name="text-xs font-semibold text-slate-500 mb-1",
                        ),
                        rx.box(
                            rx.hstack(
                                rx.box(
                                    CategoriaState.icono_preview,
                                    class_name="flex h-12 min-w-12 items-center justify-center rounded-2xl px-3 text-sm font-black tracking-[0.22em] text-white shadow-md",
                                    style={"background_color": CategoriaState.color},
                                ),
                                rx.vstack(
                                    rx.text(
                                        "Se genera automáticamente",
                                        class_name="text-sm font-semibold text-slate-700 dark:text-slate-200",
                                    ),
                                    rx.text(
                                        "Usamos las primeras 3 letras del nombre para tus categorías personalizadas.",
                                        class_name="text-xs text-slate-500 dark:text-slate-400",
                                    ),
                                    spacing="0",
                                    align_items="start",
                                ),
                                spacing="3",
                                align_items="center",
                                width="100%",
                            ),
                            class_name="w-full rounded-2xl border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-800/80 p-3",
                        ),
                        spacing="0",
                        align_items="start",
                    ),
                    rx.vstack(
                        rx.text(
                            "Color",
                            class_name="text-xs font-semibold text-slate-500 mb-1",
                        ),
                        rx.el.input(
                            type="color",
                            value=CategoriaState.color,
                            on_change=CategoriaState.set_color,
                            class_name="w-full h-[46px] p-1 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 cursor-pointer",
                        ),
                        spacing="0",
                        align_items="start",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                    class_name="mt-4",
                ),
                rx.button(
                    rx.cond(
                        CategoriaState.categoria_id_editando,
                        "Actualizar",
                        "Guardar Categoría",
                    ),
                    on_click=CategoriaState.save,
                    class_name="w-full bg-[#2094f3] text-white font-bold py-4 rounded-xl shadow-lg shadow-[#2094f3]/25 mt-8 transition-all active:scale-95",
                ),
                width="100%",
                spacing="0",
            ),
            width="100%",
            spacing="0",
        ),
        on_close=CategoriaState.toggle_formulario,
    )


def categorias_page() -> rx.Component:
    return base_layout(
        # Header
        rx.box(
            rx.hstack(
                rx.link(
                    rx.box(
                        "arrow_back_ios",
                        class_name="material-symbols-outlined text-[#2094f3]",
                    ),
                    href="/",
                    class_name="size-10 flex items-center justify-center",
                ),
                rx.heading(
                    "Categorías",
                    class_name="text-slate-900 dark:text-slate-100 text-lg font-bold flex-1 text-center",
                ),
                rx.box(
                    rx.button(
                        rx.box("add", class_name="material-symbols-outlined"),
                        on_click=lambda: [
                            CategoriaState.start_create(),
                            CategoriaState.set_mostrar_formulario(True),
                        ],
                        class_name="flex items-center justify-center rounded-full h-10 w-10 bg-[#2094f3] text-white shadow-lg shadow-[#2094f3]/30",
                    ),
                    class_name="size-10 flex items-center justify-end",
                ),
                width="100%",
                align_items="center",
            ),
            class_name="sticky top-0 z-10 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md px-4 py-4 border-b border-slate-100 dark:border-slate-800",
        ),
        # Content
        rx.box(
            rx.vstack(
                # Predefined
                rx.box(
                    rx.hstack(
                        rx.text(
                            "PREDEFINIDAS",
                            class_name="text-slate-900 dark:text-slate-100 text-sm font-bold uppercase tracking-wider",
                        ),
                        rx.spacer(),
                        rx.text(
                            "Solo lectura",
                            class_name="text-xs text-slate-400 font-medium",
                        ),
                        width="100%",
                        margin_bottom="4",
                    ),
                    rx.grid(
                        rx.foreach(
                            CategoriaState.categorias,
                            lambda c: rx.cond(
                                c.es_predefinida, _categoria_card(c), rx.fragment()
                            ),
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
                        rx.text(
                            "MIS CATEGORÍAS",
                            class_name="text-slate-900 dark:text-slate-100 text-sm font-bold uppercase tracking-wider",
                        ),
                        rx.spacer(),
                        width="100%",
                        margin_bottom="4",
                    ),
                    rx.vstack(
                        rx.cond(
                            CategoriaState.is_loading,
                            _categorias_skeleton(),
                            rx.cond(
                                CategoriaState.categorias_personalizadas,
                                rx.grid(
                                    rx.foreach(
                                        CategoriaState.categorias_personalizadas,
                                        _categoria_card,
                                    ),
                                    columns="1",
                                    spacing="3",
                                    width="100%",
                                ),
                                empty_state(
                                    "category",
                                    "Todavía no tenés categorías propias",
                                ),
                            ),
                        ),
                        rx.button(
                            rx.hstack(
                                rx.box(
                                    "add_circle",
                                    class_name="material-symbols-outlined text-[#2094f3]",
                                ),
                                rx.text(
                                    "Nueva",
                                    class_name="text-slate-400 text-sm font-medium",
                                ),
                                spacing="2",
                                align_items="center",
                            ),
                            on_click=lambda: [
                                CategoriaState.start_create(),
                                CategoriaState.set_mostrar_formulario(True),
                            ],
                            class_name="flex items-center justify-center p-3 rounded-xl border-2 border-dashed border-slate-200 dark:border-slate-700 hover:border-[#2094f3] transition-colors bg-transparent h-full",
                        ),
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

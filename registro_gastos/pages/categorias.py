import reflex as rx

from registro_gastos.models.categoria import Categoria
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.categoria_state import CategoriaState


def _categoria_row(c: Categoria) -> rx.Component:
    actions = rx.cond(
        c.es_predefinida,
        rx.badge("Sistema", color_scheme="gray"),
        rx.hstack(
            rx.button(
                "Editar",
                on_click=lambda categoria_id=c.id: CategoriaState.start_edit(
                    categoria_id
                ),
                variant="outline",
                size="2",
            ),
            rx.button(
                "Eliminar",
                on_click=lambda categoria_id=c.id: CategoriaState.delete(categoria_id),
                color_scheme="red",
                variant="outline",
                size="2",
            ),
            spacing="2",
        ),
    )

    return rx.hstack(
        rx.hstack(
            rx.text(c.icono),
            rx.text(c.nombre),
            rx.spacer(),
            rx.box(width="14px", height="14px", background_color=c.color),
            spacing="2",
            align_items="center",
            width="100%",
        ),
        rx.spacer(),
        actions,
        width="100%",
        padding="3",
        border="1px solid #E5E7EB",
        border_radius="8px",
        align_items="center",
    )


def categorias_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.hstack(
                rx.heading("Categorías", size="7"),
                rx.spacer(),
                rx.link("Inicio", href="/"),
                rx.link("Tarjetas", href="/tarjetas"),
                rx.link("Gastos", href="/gastos"),
                rx.link("Reporte mensual", href="/reporte-mensual"),
                rx.button("Logout", on_click=AuthState.logout),
                width="100%",
                align_items="center",
            ),
            rx.cond(
                CategoriaState.error,
                rx.callout(
                    CategoriaState.error,
                    icon="triangle_alert",
                    color_scheme="red",
                ),
                rx.fragment(),
            ),
            rx.cond(
                CategoriaState.success,
                rx.callout(
                    CategoriaState.success,
                    icon="check",
                    color_scheme="green",
                ),
                rx.fragment(),
            ),
            rx.vstack(
                rx.heading(
                    rx.cond(
                        CategoriaState.categoria_id_editando.is_not_none(),
                        "Editar categoría",
                        "Nueva categoría",
                    ),
                    size="5",
                ),
                rx.form(
                    rx.vstack(
                        rx.input(
                            placeholder="Nombre (ej: Supermercado)",
                            value=CategoriaState.nombre,
                            on_change=CategoriaState.set_nombre,
                            width="100%",
                        ),
                        rx.input(
                            placeholder="Icono (ej: 🛒)",
                            value=CategoriaState.icono,
                            on_change=CategoriaState.set_icono,
                            width="100%",
                        ),
                        rx.input(
                            placeholder="Color (ej: #4CAF50)",
                            value=CategoriaState.color,
                            on_change=CategoriaState.set_color,
                            width="100%",
                        ),
                        rx.hstack(
                            rx.button(
                                rx.cond(
                                    CategoriaState.categoria_id_editando.is_not_none(),
                                    "Guardar cambios",
                                    "Crear categoría",
                                ),
                                type="button",
                                on_click=CategoriaState.save,
                                width="100%",
                            ),
                            rx.button(
                                "Cancelar",
                                type="button",
                                on_click=CategoriaState.start_create,
                                variant="outline",
                                width="100%",
                            ),
                            width="100%",
                            spacing="2",
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    reset_on_submit=False,
                    width="100%",
                ),
                width="100%",
                padding="4",
                border="1px solid #E5E7EB",
                border_radius="8px",
            ),
            rx.hstack(
                rx.heading("Listado", size="5"),
                rx.spacer(),
                rx.button(
                    "Refrescar",
                    on_click=CategoriaState.load_categorias,
                    variant="outline",
                ),
                width="100%",
                align_items="center",
            ),
            rx.cond(
                CategoriaState.categorias,
                rx.vstack(
                    rx.foreach(CategoriaState.categorias, _categoria_row),
                    spacing="3",
                    width="100%",
                ),
                rx.callout(
                    "No hay categorías disponibles",
                    icon="info",
                    color_scheme="gray",
                ),
            ),
            spacing="4",
            width="100%",
            padding_top="8",
        ),
        max_width="900px",
        on_mount=CategoriaState.load_categorias,
    )

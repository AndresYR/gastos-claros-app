import reflex as rx

from registro_gastos.components.cards import card_container


def status_message(error_state: rx.Var, success_state: rx.Var) -> rx.Component:
    """Muestra mensajes de error o éxito de forma consistente."""
    return rx.fragment(
        rx.cond(
            error_state,
            rx.callout(
                error_state,
                icon="triangle_alert",
                color_scheme="red",
                class_name="w-full mb-4 animate-in fade-in slide-in-from-top-1",
            ),
        ),
        rx.cond(
            success_state,
            rx.callout(
                success_state,
                icon="check_circle",
                color_scheme="green",
                class_name="w-full mb-4 animate-in fade-in slide-in-from-top-1",
            ),
        ),
    )


def empty_state(icon: str, message: str) -> rx.Component:
    """Estado visual cuando no hay datos para mostrar."""
    return rx.vstack(
        rx.box(
            icon,
            class_name="material-symbols-outlined text-6xl text-slate-200 dark:text-slate-800 mb-2 animate-pulse",
        ),
        rx.text(
            message,
            class_name="text-slate-400 text-sm font-medium text-center max-w-[200px]",
        ),
        width="100%",
        align_items="center",
        justify_content="center",
        padding_y="12",
        spacing="1",
    )


def skeleton_block(class_name: str = "", **props) -> rx.Component:
    """Bloque base reutilizable para placeholders de carga."""
    base_class = "animate-pulse rounded-md bg-slate-200/80 dark:bg-slate-800/80"
    return rx.box(class_name=f"{base_class} {class_name}".strip(), **props)


def skeleton_list_item(class_name: str = "") -> rx.Component:
    """Placeholder consistente para filas tipo lista/card."""
    return card_container(
        rx.hstack(
            skeleton_block(class_name="size-12 rounded-xl"),
            rx.vstack(
                skeleton_block(class_name="h-4 w-40 max-w-full"),
                skeleton_block(class_name="h-3 w-24"),
                spacing="2",
                align_items="start",
                class_name="flex-1",
            ),
            rx.vstack(
                skeleton_block(class_name="h-4 w-16"),
                skeleton_block(class_name="h-3 w-12 rounded-full"),
                spacing="2",
                align_items="end",
            ),
            spacing="4",
            align_items="center",
            width="100%",
        ),
        class_name=f"p-3 {class_name}".strip(),
    )

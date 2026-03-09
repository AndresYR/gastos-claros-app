import reflex as rx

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

import reflex as rx

def modal_overlay(*children, on_close: rx.event.EventSpec = None) -> rx.Component:
    """Envoltorio base para todos los modales (Overlay + Centrado)."""
    return rx.box(
        rx.box(
            rx.vstack(
                *children,
                width="100%",
                spacing="0",
                align_items="stretch",
            ),
            width="100%",
            max_width="420px",
            class_name="bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-100 dark:border-slate-800 animate-in zoom-in-95 duration-200 p-8",
            on_click=rx.stop_propagation,
        ),
        class_name="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-200",
        on_click=on_close,
    )

def modal_header(title: str, on_close: rx.event.EventSpec) -> rx.Component:
    """Cabecera estándar para modales con título y botón de cierre."""
    return rx.hstack(
        rx.heading(title, class_name="text-lg font-bold"),
        rx.spacer(),
        rx.button(
            rx.box("close", class_name="material-symbols-outlined text-slate-400"),
            on_click=on_close,
            variant="ghost",
            size="1",
        ),
        width="100%",
        align_items="center",
        margin_bottom="4",
    )

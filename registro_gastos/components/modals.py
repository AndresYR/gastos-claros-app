import reflex as rx

def modal_overlay(*children, on_close: rx.event.EventSpec = None) -> rx.Component:
    """Envoltorio base para todos los modales (Overlay + Centrado)."""
    return rx.box(
        rx.box(
            *children,
            width="100%",
            max_width="400px",
            padding="6",
            class_name="bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-100 dark:border-slate-800 animate-in zoom-in-95 duration-200",
            on_click=lambda e: e.stop_propagation(), # Evita cerrar al hacer clic dentro
        ),
        class_name="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-200",
        on_click=on_close, # Cierra al hacer clic fuera si se pasa el handler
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

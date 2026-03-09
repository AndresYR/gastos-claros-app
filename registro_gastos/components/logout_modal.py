import reflex as rx
from registro_gastos.state.auth_state import AuthState

def logout_confirmation_modal() -> rx.Component:
    """Modal de confirmación para cerrar sesión."""
    return rx.box(
        rx.vstack(
            rx.box(
                rx.box("logout", class_name="material-symbols-outlined text-red-500 text-4xl"),
                class_name="size-16 rounded-full bg-red-50 dark:bg-red-950/30 flex items-center justify-center mb-2",
            ),
            rx.vstack(
                rx.heading("¿Cerrar Sesión?", class_name="text-xl font-bold text-slate-900 dark:text-white text-center"),
                rx.text(
                    "¿Estás seguro que quieres salir? Tendrás que volver a ingresar.",
                    class_name="text-sm text-slate-500 dark:text-slate-400 text-center max-w-[240px]"
                ),
                align_items="center",
                spacing="2",
                width="100%",
            ),
            rx.hstack(
                rx.button(
                    "Cancelar",
                    on_click=AuthState.toggle_confirmacion_logout,
                    variant="ghost",
                    class_name="flex-1 py-3 text-slate-600 dark:text-slate-400 font-semibold hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl transition-all",
                ),
                rx.button(
                    "Sí, salir",
                    on_click=AuthState.logout,
                    class_name="flex-1 py-3 bg-red-500 hover:bg-red-600 text-white font-bold rounded-xl shadow-lg shadow-red-500/20 transition-all active:scale-95",
                ),
                width="100%",
                spacing="3",
                padding_top="6",
            ),
            align_items="center",
            width="100%",
            max_width="320px",
            padding="8",
            class_name="bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-100 dark:border-slate-800",
        ),
        class_name="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-slate-900/60 backdrop-blur-sm",
    )

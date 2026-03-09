import reflex as rx
from registro_gastos.state.auth_state import AuthState
from registro_gastos.components.modals import modal_overlay

def logout_confirmation_modal() -> rx.Component:
    """Modal de confirmación para cerrar sesión usando modal_overlay."""
    return modal_overlay(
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
        ),
        on_close=AuthState.toggle_confirmacion_logout
    )

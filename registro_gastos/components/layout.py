import reflex as rx
from registro_gastos.components.navbar import bottom_navbar
from registro_gastos.components.logout_modal import logout_confirmation_modal
from registro_gastos.state.auth_state import AuthState

def base_layout(*children, active_page: str = "", **props) -> rx.Component:
    """Componente base que envuelve el contenido de cada página con el estilo y navegación común."""
    return rx.box(
        rx.box(
            # El contenido de la página
            *children,
            
            # Modal de confirmación de logout (global)
            rx.cond(
                AuthState.mostrando_confirmacion_logout,
                logout_confirmation_modal()
            ),
            
            # Barra de navegación inferior
            bottom_navbar(active_page=active_page),
            
            class_name="relative mx-auto max-w-[430px] min-h-screen bg-[#f5f7f8] dark:bg-[#101a22] flex flex-col pb-32 w-full",
        ),
        class_name="bg-[#f5f7f8] dark:bg-[#101a22] font-display text-slate-900 dark:text-slate-100 antialiased overflow-x-hidden min-h-screen flex justify-center",
        **props
    )

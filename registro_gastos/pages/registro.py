import reflex as rx
from registro_gastos.state.auth_state import AuthState
from registro_gastos.components.forms import form_input, form_button

def registro_page() -> rx.Component:
    return rx.box(
        rx.box(
            # Header / Navigation
            rx.hstack(
                rx.link(
                    rx.box("arrow_back_ios_new", class_name="material-symbols-outlined text-slate-900 dark:text-slate-100"),
                    href="/login",
                    class_name="size-12 flex items-center justify-center"
                ),
                rx.heading("Registro", class_name="text-slate-900 dark:text-slate-100 text-lg font-bold flex-1 text-center pr-12"),
                width="100%", 
                align_items="center",
                class_name="mb-4"
            ),
            # Branding Section
            rx.vstack(
                rx.box(
                    rx.box("account_balance_wallet", class_name="material-symbols-outlined text-[#2094f3] text-5xl"),
                    class_name="bg-[#2094f3]/10 p-4 rounded-full mb-4"
                ),
                rx.heading("Gastos Claros", class_name="text-slate-900 dark:text-slate-100 tracking-tight text-[32px] font-bold"),
                rx.text(
                    "Creá una cuenta para empezar a gestionar tus finanzas en pareja o familia",
                    class_name="text-slate-600 dark:text-slate-400 text-base font-normal pt-2 text-center max-w-[280px]"
                ),
                class_name="mb-8",
                align_items="center",
                width="100%",
            ),
            # Error Callout
            rx.cond(
                AuthState.error,
                rx.callout(
                    AuthState.error,
                    icon="triangle_alert",
                    color_scheme="red",
                    class_name="mb-6 w-full"
                ),
            ),
            # Registration Form
            rx.form(
                rx.vstack(
                    form_input(
                        label="Nombre completo",
                        name="nombre",
                        icon="person",
                        placeholder="Tu nombre y apellido",
                    ),
                    form_input(
                        label="Email",
                        name="email",
                        icon="mail",
                        placeholder="ejemplo@correo.com",
                        type="email",
                    ),
                    form_input(
                        label="Contraseña",
                        name="password",
                        icon="lock",
                        placeholder="Crea una contraseña",
                        type="password",
                    ),
                    form_button("Crear Cuenta"),
                    spacing="5",
                    width="100%",
                ),
                on_submit=AuthState.signup,
                reset_on_submit=False,
                width="100%",
            ),
            # Footer Link
            rx.vstack(
                rx.hstack(
                    rx.text("¿Ya tenés cuenta?", class_name="text-slate-600 dark:text-slate-400 text-sm"),
                    rx.link("Iniciá sesión", href="/login", class_name="text-[#2094f3] font-bold hover:underline ml-1 text-sm"),
                    class_name="mt-8",
                ),
                class_name="pb-12 w-full",
                align_items="center",
            ),
            class_name="w-full max-w-[400px] flex flex-col items-center",
        ),
        class_name="bg-[#f5f7f8] dark:bg-[#101a22] font-display text-slate-900 dark:text-slate-100 min-h-screen flex items-center justify-center p-4",
    )

import reflex as rx
from registro_gastos.state.auth_state import AuthState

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
                    rx.vstack(
                        rx.text("Nombre completo", class_name="text-slate-900 dark:text-slate-100 text-sm font-semibold ml-1"),
                        rx.box(
                            rx.box("person", class_name="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"),
                            rx.el.input(
                                name="nombre",
                                placeholder="Tu nombre y apellido",
                                required=True,
                                class_name="w-full rounded-xl text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-[#2094f3]/50 border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 h-14 pl-12 pr-4 placeholder:text-slate-400 text-base font-normal transition-all outline-none",
                            ),
                            class_name="relative w-full"
                        ),
                        spacing="2", align_items="start", width="100%",
                    ),
                    rx.vstack(
                        rx.text("Email", class_name="text-slate-900 dark:text-slate-100 text-sm font-semibold ml-1"),
                        rx.box(
                            rx.box("mail", class_name="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"),
                            rx.el.input(
                                name="email",
                                placeholder="ejemplo@correo.com",
                                type="email",
                                required=True,
                                class_name="w-full rounded-xl text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-[#2094f3]/50 border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 h-14 pl-12 pr-4 placeholder:text-slate-400 text-base font-normal transition-all outline-none",
                            ),
                            class_name="relative w-full"
                        ),
                        spacing="2", align_items="start", width="100%",
                    ),
                    rx.vstack(
                        rx.text("Contraseña", class_name="text-slate-900 dark:text-slate-100 text-sm font-semibold ml-1"),
                        rx.box(
                            rx.box("lock", class_name="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"),
                            rx.el.input(
                                name="password",
                                placeholder="Crea una contraseña",
                                type="password",
                                required=True,
                                class_name="w-full rounded-xl text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-[#2094f3]/50 border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 h-14 pl-12 pr-12 placeholder:text-slate-400 text-base font-normal transition-all outline-none",
                            ),
                            rx.box("visibility", class_name="material-symbols-outlined absolute right-4 top-1/2 -translate-y-1/2 text-slate-400 cursor-pointer"),
                            class_name="relative w-full"
                        ),
                        spacing="2", align_items="start", width="100%",
                    ),
                    rx.button(
                        "Crear Cuenta",
                        type="submit",
                        class_name="mt-4 flex h-14 w-full items-center justify-center rounded-xl bg-[#2094f3] text-white text-lg font-bold tracking-tight shadow-lg shadow-[#2094f3]/25 active:scale-[0.98] transition-transform",
                    ),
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

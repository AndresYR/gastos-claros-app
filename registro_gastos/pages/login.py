import reflex as rx
from registro_gastos.state.auth_state import AuthState

def login_page() -> rx.Component:
    return rx.box(
        rx.box(
            # App Logo & Branding
            rx.vstack(
                rx.box(
                    rx.box("payments", class_name="material-symbols-outlined text-[#2094f3] text-4xl"),
                    class_name="inline-flex items-center justify-center w-16 h-16 bg-[#2094f3]/10 rounded-xl mb-4"
                ),
                rx.heading("Gastos Claros", class_name="text-3xl font-bold tracking-tight text-slate-900 dark:text-white"),
                rx.text("Finanzas compartidas, sin complicaciones", class_name="text-slate-500 dark:text-slate-400 mt-2"),
                class_name="mb-8 text-center",
                align_items="center",
            ),
            # Login Card
            rx.box(
                rx.heading("Iniciar Sesión", class_name="text-xl font-semibold mb-6"),
                rx.cond(
                    AuthState.error,
                    rx.callout(
                        AuthState.error,
                        icon="triangle_alert",
                        color_scheme="red",
                        class_name="mb-6"
                    ),
                ),
                rx.form(
                    rx.vstack(
                        # Email Field
                        rx.vstack(
                            rx.text("Correo electrónico", class_name="text-sm font-medium text-slate-700 dark:text-slate-300"),
                            rx.box(
                                rx.box("mail", class_name="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 text-lg"),
                                rx.el.input(
                                    name="email",
                                    placeholder="ejemplo@correo.com",
                                    type="email",
                                    required=True,
                                    class_name="w-full pl-10 pr-4 py-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg focus:ring-2 focus:ring-[#2094f3] focus:border-[#2094f3] outline-none transition-all placeholder:text-slate-400 text-slate-900 dark:text-slate-100 text-sm",
                                ),
                                class_name="relative w-full"
                            ),
                            spacing="2", align_items="start", width="100%",
                        ),
                        # Password Field
                        rx.vstack(
                            rx.hstack(
                                rx.text("Contraseña", class_name="text-sm font-medium text-slate-700 dark:text-slate-300"),
                                rx.spacer(),
                                rx.link("¿Olvidaste tu contraseña?", href="#", class_name="text-xs text-[#2094f3] font-medium hover:underline"),
                                width="100%",
                            ),
                            rx.box(
                                rx.box("lock", class_name="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 text-lg"),
                                rx.el.input(
                                    name="password",
                                    placeholder="••••••••",
                                    type="password",
                                    required=True,
                                    class_name="w-full pl-10 pr-12 py-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg focus:ring-2 focus:ring-[#2094f3] focus:border-[#2094f3] outline-none transition-all placeholder:text-slate-400 text-slate-900 dark:text-slate-100 text-sm",
                                ),
                                rx.button(
                                    rx.box("visibility", class_name="material-symbols-outlined text-xl"),
                                    type="button",
                                    variant="ghost",
                                    class_name="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 p-0 h-auto",
                                ),
                                class_name="relative w-full"
                            ),
                            spacing="2", align_items="start", width="100%",
                        ),
                        # Submit Button
                        rx.button(
                            "Ingresar",
                            type="submit",
                            class_name="w-full bg-[#2094f3] hover:bg-[#2094f3]/90 text-white font-semibold py-3.5 rounded-lg transition-colors shadow-md shadow-[#2094f3]/20 mt-4",
                        ),
                        spacing="5",
                        width="100%",
                    ),
                    on_submit=AuthState.login,
                    reset_on_submit=False,
                    width="100%",
                ),
                class_name="w-full bg-white dark:bg-slate-900 p-8 rounded-xl shadow-sm border border-slate-200 dark:border-slate-800",
            ),
            # Registration Link
            rx.hstack(
                rx.text("¿No tenés cuenta?", class_name="text-sm text-slate-500 dark:text-slate-400"),
                rx.link("Registrate", href="/registro", class_name="text-sm text-[#2094f3] font-semibold hover:underline"),
                class_name="mt-8",
                spacing="1",
            ),
            # Illustration Placeholder
            rx.box(
                rx.box(
                    rx.box("account_balance_wallet", class_name="material-symbols-outlined text-5xl text-[#2094f3]/30"),
                    class_name="h-32 w-full bg-[#2094f3]/5 rounded-3xl flex items-center justify-center border border-dashed border-[#2094f3]/20"
                ),
                class_name="mt-12 w-full px-8 opacity-40"
            ),
            class_name="w-full max-w-[400px] flex flex-col items-center",
        ),
        class_name="bg-[#f5f7f8] dark:bg-[#101a22] font-display text-slate-900 dark:text-slate-100 min-h-screen flex items-center justify-center p-4",
    )

import reflex as rx

from registro_gastos.state.auth_state import AuthState


def login_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Iniciar sesión", size="7"),
            rx.cond(
                AuthState.error,
                rx.callout(
                    AuthState.error,
                    icon="triangle_alert",
                    color_scheme="red",
                ),
                rx.fragment(),
            ),
            rx.form(
                rx.vstack(
                    rx.input(
                        name="email",
                        placeholder="Email",
                        type="email",
                        width="100%",
                    ),
                    rx.input(
                        name="password",
                        placeholder="Contraseña",
                        type="password",
                        width="100%",
                    ),
                    rx.button("Entrar", type="submit", width="100%"),
                    spacing="3",
                    width="100%",
                ),
                on_submit=AuthState.login,
                reset_on_submit=False,
                width="100%",
            ),
            rx.link("Crear cuenta", href="/registro"),
            spacing="4",
            max_width="420px",
            width="100%",
            padding_top="8",
        ),
        max_width="800px",
    )

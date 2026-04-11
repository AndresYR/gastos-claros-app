"""
Ejemplo de uso de rx.toast para verificar la API correcta.
Este archivo es solo para documentación - NO es parte del app.
"""

import reflex as rx


class ToastExampleState(rx.State):
    """Ejemplo de cómo usar rx.toast en handlers."""

    counter: int = 0

    @rx.event
    def show_success(self):
        """Ejemplo de toast de éxito."""
        yield rx.toast.success(
            "Operación exitosa!",
            description="Los datos se guardaron correctamente",
            duration=4000,
        )

    @rx.event
    def show_error(self):
        """Ejemplo de toast de error."""
        yield rx.toast.error(
            "Error al procesar",
            description="Por favor intenta nuevamente",
            duration=6000,
        )

    @rx.event
    def show_warning(self):
        """Ejemplo de toast de advertencia."""
        yield rx.toast.warning(
            "Advertencia",
            description="Esta acción no se puede deshacer",
        )

    @rx.event
    def show_info(self):
        """Ejemplo de toast informativo."""
        yield rx.toast.info(
            "Información",
            description="Los cambios se guardan automáticamente",
        )

    @rx.event
    async def async_save_operation(self):
        """Ejemplo de handler async con toast."""
        # Simular operación async
        import asyncio

        await asyncio.sleep(1)

        self.counter += 1

        # Mostrar toast de éxito
        yield rx.toast.success(f"Guardado! Contador: {self.counter}")

        # Puedes hacer yield de múltiples eventos
        # yield SomeOtherState.refresh()


def toast_demo() -> rx.Component:
    """Página de demostración de toasts."""
    return rx.container(
        rx.vstack(
            rx.heading("Demo de Toasts", size="6"),
            rx.text("Haz clic en los botones para ver diferentes tipos de toast:"),
            rx.hstack(
                rx.button(
                    "✓ Éxito",
                    on_click=ToastExampleState.show_success,
                    color_scheme="green",
                ),
                rx.button(
                    "✗ Error",
                    on_click=ToastExampleState.show_error,
                    color_scheme="red",
                ),
                rx.button(
                    "⚠ Advertencia",
                    on_click=ToastExampleState.show_warning,
                    color_scheme="yellow",
                ),
                rx.button(
                    "ℹ Info",
                    on_click=ToastExampleState.show_info,
                    color_scheme="blue",
                ),
                spacing="4",
            ),
            rx.divider(),
            rx.button(
                "Async Operation",
                on_click=ToastExampleState.async_save_operation,
                variant="outline",
            ),
            rx.text(f"Counter: {ToastExampleState.counter}"),
            spacing="6",
            padding="8",
        ),
        max_width="600px",
        padding_y="8",
    )


# NOTA: Para usar en el app principal, asegurarse que rx.toast.provider
# está incluido (viene por defecto en rx.App)
# app = rx.App()
# app.add_page(toast_demo, route="/toast-demo")

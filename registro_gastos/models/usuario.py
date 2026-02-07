import reflex as rx


class Usuario(rx.Model, table=True):
    """Modelo de prueba para verificar conexión"""

    nombre: str
    email: str

import os

import reflex as rx
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

config = rx.Config(
    app_name="registro_gastos",
    db_url=os.getenv("DATABASE_URL"),
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ],
)

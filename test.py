# test_conexion.py
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

print(f"Intentando conectar a: {DATABASE_URL[:50]}...")  # Solo muestra inicio

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version()"))
        version = result.fetchone()
        print("✅ Conexión exitosa!")
        print(f"PostgreSQL version: {version[0][:50]}...")
except Exception as e:
    print(f"❌ Error de conexión: {e}")

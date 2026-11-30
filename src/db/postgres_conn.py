"""
Gestión de conexión transaccional a PostgreSQL (puerto 5433 en host local).
"""

from contextlib import contextmanager
import os
from pathlib import Path
from typing import Iterator

from dotenv import load_dotenv
import psycopg


def _cargar_entorno() -> None:
    project_root = Path(__file__).resolve().parents[2]
    env_path = project_root / ".env"
    if env_path.exists():
        load_dotenv(env_path)


@contextmanager
def conectar_postgres() -> Iterator[psycopg.Connection]:
    """
    Context manager transaccional:
    - Si todo termina sin error -> COMMIT automático.
    - Si ocurre cualquier excepción -> ROLLBACK automático.
    """
    _cargar_entorno()

    host = os.getenv("POSTGRES_HOST", "localhost")
    port = int(os.getenv("POSTGRES_PORT", "5432"))

    # Desde Windows hacia el contenedor de-postgres-warehouse se usa localhost:5433
    if host == "postgres-warehouse" and not Path("/.dockerenv").exists():
        host = "localhost"
        if port == 5432:
            port = 5433

    conn = psycopg.connect(
        host=host,
        port=port,
        dbname=os.getenv("POSTGRES_DATABASE", "warehouse"),
        user=os.getenv("POSTGRES_USER", "warehouse_user"),
        password=os.getenv("POSTGRES_PASSWORD", ""),
        autocommit=False,
    )
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
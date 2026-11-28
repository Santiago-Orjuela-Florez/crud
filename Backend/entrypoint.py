import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import text

from Backend.src.config.database.session import engine

BASE_DIR = Path(__file__).resolve().parent.parent
SEEDERS_PATH = BASE_DIR / "scripts_db" / "seeders.sql"


def run_migrations() -> None:
    print("Ejecutando migraciones de Alembic...", flush=True)
    subprocess.run(
        [sys.executable, "-m", "alembic", "-c", "Backend/alembic.ini", "upgrade", "head"],
        check=True,
    )


def run_seeders() -> None:
    if not SEEDERS_PATH.exists():
        print(f"Archivo de seeders no encontrado: {SEEDERS_PATH}", flush=True)
        return

    print(f"Ejecutando seeders desde {SEEDERS_PATH.name}...", flush=True)
    raw_sql = SEEDERS_PATH.read_text(encoding="utf-8")
    statements = [
        stmt.strip()
        for stmt in raw_sql.split(";")
        if stmt.strip()
        and any(
            line.strip() and not line.strip().startswith("--")
            for line in stmt.splitlines()
        )
    ]

    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))

    print("Seeders aplicados correctamente.", flush=True)


def main() -> None:
    run_migrations()
    run_seeders()
    print("Iniciando servidor FastAPI...", flush=True)
    os.execvp(
        "uvicorn",
        ["uvicorn", "Backend.main:app", "--host", "0.0.0.0", "--port", "8000"],
    )


if __name__ == "__main__":
    main()

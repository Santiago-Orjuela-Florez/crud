from sqlalchemy import text
from Backend.src.config.database.session import engine

def check_db_connection() -> None:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print(f"Conexión exitosa: {result.scalar()}")

if __name__ == "__main__":
    check_db_connection()
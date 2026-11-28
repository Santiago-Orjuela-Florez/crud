FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

# Instalar solo las dependencias del backend aprovechando cache de capas
COPY Backend/requirements.txt ./Backend/requirements.txt
RUN pip install --no-cache-dir -r Backend/requirements.txt

# Copiar unicamente el codigo fuente, migraciones y seeders necesarios
COPY Backend/src ./Backend/src
COPY Backend/alembic ./Backend/alembic
COPY Backend/alembic.ini Backend/main.py Backend/entrypoint.py ./Backend/
COPY scripts_db/seeders.sql ./scripts_db/seeders.sql

# Ejecutar con usuario sin privilegios
RUN adduser --disabled-password --gecos "" appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["python", "Backend/entrypoint.py"]

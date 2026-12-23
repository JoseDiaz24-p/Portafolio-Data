# ==========================================
# IMAGEN BASE
# ==========================================

FROM python:3.14-slim


# ==========================================
# VARIABLES DE ENTORNO
# ==========================================

# Evitar la generación de archivos .pyc.
ENV PYTHONDONTWRITEBYTECODE=1

# Mostrar los logs en tiempo real.
ENV PYTHONUNBUFFERED=1

# Utilizar almacenamiento local por defecto.
ENV LOAD_MODE=local


# ==========================================
# DIRECTORIO DE TRABAJO
# ==========================================

WORKDIR /app


# ==========================================
# INSTALACIÓN DE DEPENDENCIAS
# ==========================================

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt


# ==========================================
# COPIA DEL PROYECTO
# ==========================================

COPY src/ ./src/

COPY tests/ ./tests/

COPY run_pipeline.py .


# ==========================================
# DIRECTORIO DE SALIDA
# ==========================================

RUN mkdir -p output


# ==========================================
# EJECUCIÓN DEL PIPELINE
# ==========================================

CMD ["python", "run_pipeline.py"]
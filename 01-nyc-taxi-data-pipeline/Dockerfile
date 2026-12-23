# Imagen base oficial de Python.
FROM python:3.14-slim

# Evitar la generación de archivos .pyc.
ENV PYTHONDONTWRITEBYTECODE=1

# Mostrar inmediatamente los mensajes del pipeline.
ENV PYTHONUNBUFFERED=1

# Configurar almacenamiento local por defecto.
ENV LOAD_MODE=local

# Directorio de trabajo dentro del contenedor.
WORKDIR /app

# Copiar primero las dependencias.
COPY requirements.txt .

# Instalar las dependencias del proyecto.
RUN python -m pip install --no-cache-dir -r requirements.txt

# Copiar los módulos del pipeline.
COPY src/ ./src/

# Copiar las pruebas automatizadas.
COPY tests/ ./tests/

# Copiar el archivo principal.
COPY run_pipeline.py .

# Crear el directorio de salida.
RUN mkdir -p output

# Ejecutar el pipeline al iniciar el contenedor.
CMD ["python", "run_pipeline.py"]
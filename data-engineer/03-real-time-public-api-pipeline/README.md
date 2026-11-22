# 🌦️ Real-Time Public API Data Pipeline

## Proyecto 04 — Data Engineering

Pipeline de datos desarrollado en **Python, Pandas y Requests** para extraer información meteorológica desde la API pública **Open-Meteo**, procesarla y almacenarla en una arquitectura de capas **RAW/CLEAN** utilizando **Supabase / PostgreSQL**.

El proyecto simula un flujo de ingesta periódica de datos desde una API pública, incorporando transformación, limpieza, deduplicación y carga incremental.

El pipeline implementa el siguiente flujo:


Open-Meteo API
       │
       ▼
    Extract
       │
       ▼
   RAW Data
       │
       ▼
   Transform
       │
       ▼
  CLEAN Data
       │
       ▼
Supabase / PostgreSQL
       │
       ▼
   Power BI
```

---

## 🎯 Objetivo

Construir un pipeline de datos capaz de:

- Extraer información meteorológica desde una API pública.
- Manejar errores temporales mediante reintentos automáticos.
- Almacenar la respuesta original de la API en una capa RAW.
- Transformar los datos mediante Pandas.
- Convertir variables a tipos adecuados.
- Eliminar registros con fechas inválidas.
- Eliminar observaciones duplicadas.
- Comparar los datos obtenidos con información previamente almacenada.
- Evitar la inserción de observaciones ya existentes.
- Almacenar los datos procesados en una capa CLEAN.
- Utilizar variables de entorno para las credenciales de Supabase.
- Ejecutar el pipeline mediante Docker.

---

## 🏗️ Arquitectura

                  ┌──────────────────────┐
                  │    Open-Meteo API    │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │       Extract        │
                  │       Requests       │
                  │   HTTP Retry Logic   │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │      RAW Layer       │
                  │      Supabase        │
                  │     weather_raw      │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │      Transform       │
                  │       Pandas         │
                  │    Type Conversion   │
                  │    Data Cleaning     │
                  │    Deduplication     │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     Incremental      │
                  │      Validation      │
                  │ Existing Observations│
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     CLEAN Layer      │
                  │      Supabase        │
                  │     weather_clean    │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │      Power BI        │
                  │      Analytics       │
                  └──────────────────────┘
```

---

## 🧰 Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.11+ | Desarrollo del pipeline |
| Requests | Consumo de la API y comunicación HTTP |
| Pandas | Transformación y limpieza de datos |
| Open-Meteo API | Fuente pública de datos meteorológicos |
| Supabase | Plataforma de almacenamiento |
| PostgreSQL | Base de datos utilizada por Supabase |
| python-dotenv | Gestión de variables de entorno |
| Docker | Ejecución reproducible del pipeline |
| Power BI | Visualización y análisis posterior |

---

## 📂 Estructura del proyecto


04-real-time-public-api-pipeline/
│
├── src/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
│
├── .dockerignore
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── run_pipeline.py
└── README.md
```

---

# 🔄 Etapas del Pipeline

## 1. Extract

El módulo:


src/extract.py
```

se encarga de realizar las solicitudes a la API de Open-Meteo.

La API utilizada es:


https://api.open-meteo.com/v1/forecast
```

El pipeline utiliza coordenadas geográficas para obtener información meteorológica.

Actualmente se utiliza como ejemplo:


Latitud:  -33.4489
Longitud: -70.6693
```

correspondientes a Santiago de Chile.

---

## 🌦️ Datos meteorológicos extraídos

La solicitud incluye información horaria como:

- Temperatura a 2 metros.
- Humedad relativa.
- Temperatura aparente.
- Precipitación.
- Código meteorológico.
- Presión a nivel del mar.
- Presión de superficie.
- Cobertura de nubes.
- Visibilidad.
- Velocidad del viento a 10 metros.
- Ráfagas de viento.
- Temperatura a 80 metros.
- Probabilidad de precipitación.

Además, la API devuelve información general como:

- Latitud.
- Longitud.
- Zona horaria.

---

## 🔁 Manejo de errores y reintentos

El módulo de extracción utiliza:

```python
Retry
```

junto con:

```python
HTTPAdapter
```

para realizar reintentos automáticos frente a determinados errores HTTP.

Los códigos contemplados son:


429
500
502
503
504
```

El pipeline establece un tiempo máximo de espera de:

10 segundos
```

por solicitud.

Además, se utiliza un `backoff_factor` para espaciar los reintentos.

Esto permite hacer el proceso de extracción más resistente frente a errores temporales de la API.

---

# 🗄️ 2. Carga de datos RAW

Después de obtener la respuesta de Open-Meteo, el pipeline almacena la información original en la tabla:


weather_raw
```

La carga RAW conserva:


latitud
longitud
zona_horaria
raw_data
```

La columna:


raw_data
```

contiene la respuesta completa obtenida desde la API.

Esto permite conservar los datos originales antes de aplicar las transformaciones.

---

# 🧹 3. Transform

El módulo:


src/transform.py
```

se encarga de convertir la respuesta de la API en un DataFrame de Pandas.

Durante esta etapa se extraen las variables meteorológicas y se organizan en columnas.

---

## 📊 Estructura de los datos transformados

El DataFrame generado contiene:


latitud
longitud
zona_horaria
hora_observacion
temperatura_2m
humedad_relativa
temperatura_aparente
precipitacion
codigo_tiempo
presion_nivel_mar
presion_superficie
nubosidad
visibilidad
velocidad_viento_10m
rafaga_viento
temperatura_80m
probabilidad_precipitacion
```

---

## 🔄 Conversión de tipos

La columna:


hora_observacion
```

se convierte a un tipo de fecha mediante Pandas.

Las variables meteorológicas numéricas también son convertidas a tipos numéricos para facilitar su posterior procesamiento y análisis.

---

## 🧹 Limpieza de datos

Durante la transformación se realizan controles básicos de calidad.

### Fechas inválidas

Los valores que no pueden convertirse correctamente a fecha son transformados a valores nulos y posteriormente eliminados.

### Duplicados

Las observaciones duplicadas se eliminan utilizando como clave:


latitud
longitud
hora_observacion
```

Esto permite evitar múltiples registros para la misma ubicación y hora de observación.

---

# 🔁 4. Carga incremental

Una de las características principales del proyecto es la validación incremental antes de cargar los datos CLEAN.

El módulo:


src/load.py
```

consulta previamente las observaciones existentes en:


weather_clean
```

utilizando:


latitud
longitud
hora_observacion
```

como combinación de identificación de la observación.

El proceso sigue el siguiente flujo:


Datos transformados
        │
        ▼
Consultar observaciones existentes
        │
        ▼
Comparar latitud + longitud + hora
        │
        ▼
Eliminar observaciones ya existentes
        │
        ▼
Conservar solamente registros nuevos
        │
        ▼
Insertar en weather_clean
```

De esta manera, si el pipeline vuelve a ejecutarse y la API devuelve observaciones que ya fueron almacenadas anteriormente, esas observaciones no se vuelven a insertar.

---

## 📊 Resultado de la carga incremental

Durante la carga se muestran métricas como:


Registros recibidos: X
Registros ya existentes: X
Registros nuevos: X
```

Si no existen nuevos registros:


No hay registros nuevos para cargar.
```

Esto permite observar el comportamiento incremental del pipeline durante cada ejecución.

---

# 🗃️ Capas de almacenamiento

El proyecto utiliza dos capas principales.

## RAW

Tabla:

weather_raw
```

Contiene la respuesta original obtenida desde la API.

Su objetivo es conservar los datos originales antes de la transformación.

## CLEAN

Tabla:


weather_clean
```

Contiene los datos transformados, tipados, limpiados y validados para su posterior análisis.

---

# ▶️ Ejecución del Pipeline

Antes de ejecutar el proyecto es necesario configurar las variables de entorno utilizadas para conectarse a Supabase.

El proyecto incluye:


.env.example
```

como referencia para la configuración.

Las credenciales reales deben mantenerse fuera del repositorio.

---

## Ejecución local

Desde la carpeta del proyecto:

```bash
python run_pipeline.py
```

El pipeline ejecuta las siguientes etapas:

```
[1/4] Extracción
[2/4] Carga RAW
[3/4] Transformación
[4/4] Carga CLEAN
```

El flujo general es:

```
Open-Meteo
    ↓
RAW
    ↓
Transformación
    ↓
Validación incremental
    ↓
CLEAN
```

---

# 🐳 Ejecución con Docker

El proyecto incluye:

```
Dockerfile
docker-compose.yml
```

para permitir una ejecución reproducible.

Construir la imagen:

```bash
docker compose build
```

Ejecutar el pipeline:

```bash
docker compose up
```

Para reconstruir la imagen desde cero:

```bash
docker compose build --no-cache
```

El contenedor utiliza una imagen basada en:

```
python:3.11-slim
```

---

# 🔐 Variables de entorno

Las credenciales de Supabase se gestionan mediante variables de entorno.

Ejemplo:

```
SUPABASE_URL=tu_url_de_supabase
SUPABASE_KEY=tu_clave_de_supabase
```

Estas variables deben configurarse en un archivo `.env` local.

El archivo `.env` no debe subirse al repositorio.

El proyecto incluye:

```
.env.example
```

como plantilla de configuración.

---

# 📊 Visualización

Los datos almacenados en:

```
weather_clean
```

pueden utilizarse posteriormente para análisis y visualización mediante Power BI.

El objetivo de esta capa es permitir la construcción de análisis relacionados con:

- Temperatura.
- Humedad.
- Precipitación.
- Presión atmosférica.
- Nubosidad.
- Visibilidad.
- Velocidad del viento.
- Ráfagas de viento.
- Probabilidad de precipitación.
- Evolución temporal de las variables meteorológicas.

---

# 🧪 Calidad y validación de datos

El pipeline aplica diferentes controles antes de almacenar los datos en la capa CLEAN.

Entre ellos:

- Conversión de fechas.
- Conversión de variables numéricas.
- Eliminación de fechas inválidas.
- Eliminación de duplicados.
- Comparación con registros previamente almacenados.
- Prevención de inserciones duplicadas.

La combinación de estas validaciones permite mantener una capa CLEAN preparada para análisis posteriores.

---

# 📚 Conceptos de Data Engineering aplicados

Este proyecto permite demostrar conocimientos prácticos en:

- ETL.
- API Data Ingestion.
- Data Extraction.
- Data Transformation.
- Data Cleaning.
- Data Quality.
- Data Validation.
- Deduplicación.
- Cargas incrementales.
- Arquitectura RAW/CLEAN.
- Pandas.
- Consumo de APIs REST.
- Manejo de errores HTTP.
- Retry Logic.
- Variables de entorno.
- PostgreSQL.
- Supabase.
- Docker.
- Preparación de datos para BI.

---

# 🚀 Posibles mejoras futuras

Algunas mejoras que podrían incorporarse posteriormente:

- Incorporar pruebas automatizadas.
- Implementar una clave única directamente en PostgreSQL.
- Utilizar operaciones `upsert` para reforzar la idempotencia.
- Incorporar logging estructurado.
- Permitir múltiples ciudades mediante configuración.
- Incorporar parametrización de coordenadas.
- Automatizar ejecuciones periódicas.
- Incorporar un orquestador de pipelines.
- Implementar almacenamiento histórico.
- Crear un dashboard completo en Power BI.
- Incorporar monitoreo de calidad de datos.
- Añadir métricas de ejecución del pipeline.

---

# 👨‍💻 Autor

Proyecto desarrollado como parte de mi portfolio de **Data Engineering**.

**JoseDiaz24-p / Portafolio-Data**
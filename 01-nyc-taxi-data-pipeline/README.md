# NYC Taxi Data Engineering Pipeline

Pipeline ETL para la extracción, transformación,
almacenamiento y análisis de datos públicos de NYC Taxi
Trip Records, utilizando Python, Pandas, DuckDB
y Amazon S3.

## Objetivo

Desarrollar una solución de ingeniería de datos capaz
de procesar millones de registros, aplicar reglas de
calidad y generar información preparada para análisis
y Business Intelligence.

El pipeline permite almacenar los datos procesados
localmente o en Amazon S3, facilitando su ejecución
en diferentes entornos sin modificar el código.

## Tecnologías utilizadas

- Python 3.14
- Pandas
- DuckDB
- SQL
- Amazon S3
- Apache Parquet
- ZSTD
- pytest
- GitHub Actions
- Git y GitHub

## Arquitectura

```text
Amazon S3 (Raw Data)
        |
        v
Python + DuckDB (Extracción)
        |
        v
Pandas (Validación y transformación)
        |
        v
DuckDB (Carga y compresión Parquet)
        |
        +---------------------+
        |                     |
        v                     v
Almacenamiento local      Amazon S3
        |                     |
        +----------+----------+
                   |
                   v
          DuckDB + SQL
          Análisis de datos
```

## Dataset

- Fuente: NYC Taxi & Limousine Commission.
- Dataset: Yellow Taxi Trip Records.
- Periodo del archivo: enero de 2026.
- Formato original: Parquet.
- Registros originales: 3.724.889.
- Columnas originales: 20.

Fuente oficial:

https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

El dataset original se encuentra almacenado en
Amazon S3 y se consulta mediante DuckDB.

## Estructura del proyecto

```text
01-nyc-taxi-data-pipeline/
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── analytics.py
├── tests/
│   └── test_pipeline.py
├── output/
├── run_pipeline.py
├── requirements.txt
└── README.md
```

## Etapas del pipeline

### 1. Extracción

- Conexión a Amazon S3 mediante DuckDB y httpfs.
- Lectura directa del archivo Parquet.
- Conversión de los registros a un DataFrame de Pandas.

### 2. Transformación

- Validación del esquema.
- Identificación de valores nulos.
- Detección de registros duplicados.
- Identificación de valores monetarios negativos.
- Validación de consistencia temporal.
- Generación de indicadores de calidad.
- Ingeniería de variables analíticas.

Los valores nulos y monetarios negativos se conservan
para evitar introducir supuestos o eliminar información
potencialmente relevante.

### 3. Carga

El pipeline permite dos modalidades de almacenamiento:

| Modo | Destino | Credenciales AWS |
|------|---------|------------------|
| local | Directorio output/ | No |
| s3 | Amazon S3 | Sí |

Los datos procesados se almacenan en formato Parquet
con compresión ZSTD.

Después de la carga, se verifica que la cantidad de
registros almacenados coincida con la cantidad de
registros transformados.

### 4. Análisis

Las consultas SQL se ejecutan directamente sobre
el archivo Parquet procesado.

Análisis implementados:

- KPIs generales.
- Actividad por proveedor.
- Distribución por métodos de pago.
- Actividad por hora.
- Actividad por día.
- Indicadores de calidad de datos.

## Resultados del procesamiento

| Indicador | Resultado |
|-----------|----------:|
| Registros extraídos | 3.724.889 |
| Registros eliminados | 1 |
| Registros procesados | 3.724.888 |
| Columnas originales | 20 |
| Columnas generadas | 10 |
| Columnas finales | 30 |
| Consultas analíticas | 6 |
| Pruebas automatizadas aprobadas | 10 |

## Resultados analíticos

| Indicador | Resultado |
|-----------|----------:|
| Monto total registrado | USD 108.686.701,73 |
| Monto promedio | USD 29,18 |
| Distancia promedio válida | 6,73 millas |
| Duración promedio válida | 17,46 minutos |
| Registros aptos para métricas de duración y distancia | 3.555.245 |

Los montos representan los valores registrados en el
dataset, no necesariamente ingresos efectivos.

Las métricas de duración y distancia se calculan
utilizando registros con ambas variables positivas.

## Rendimiento

Resultados observados durante una ejecución completa
en modo Amazon S3:

| Etapa | Tiempo |
|-------|-------:|
| Extracción | 20,67 s |
| Transformación | 7,32 s |
| Carga en S3 | 181,75 s |
| Análisis | 17,91 s |
| Total | 227,70 s |

Los tiempos pueden variar según el hardware, la conexión
a internet y las condiciones del servicio cloud.

## Instalación

Desde el directorio del proyecto, crear un entorno
virtual:

```bash
python -m venv .venv
```

Activar el entorno en Windows CMD:

```cmd
.venv\Scripts\activate
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

## Ejecución local

El modo local es la configuración predeterminada.

```bash
python run_pipeline.py
```

No requiere credenciales de AWS para la carga,
pero sí conexión a internet y acceso de lectura
al dataset original.

El archivo generado se encuentra en:

```text
output/yellow_tripdata_2026-01-clean.parquet
```

## Ejecución en Amazon S3

Requiere credenciales AWS previamente configuradas
y permisos de escritura y lectura sobre el destino.

En Windows CMD:

```cmd
set LOAD_MODE=s3
python run_pipeline.py
```

En PowerShell:

```powershell
$env:LOAD_MODE="s3"
python run_pipeline.py
```

En Linux o macOS:

```bash
LOAD_MODE=s3 python run_pipeline.py
```

Las credenciales no se almacenan en el código fuente.

## Ejecutar únicamente el análisis

Una vez generado el archivo Parquet local:

```bash
python -m src.analytics
```

Esto permite consultar los datos procesados sin volver
a ejecutar las etapas de extracción y transformación.

La variable LOAD_MODE debe estar en local o no estar
definida para consultar el archivo local.

## Pruebas automatizadas

```bash
python -m pytest -v
```

Las pruebas utilizan datos sintéticos y almacenamiento
temporal, sin depender de Amazon S3.

Se comprueban:

- Validación del esquema.
- Detección de datasets vacíos.
- Detección de columnas faltantes.
- Limpieza de fechas invertidas.
- Cálculo de duración.
- Conservación de montos negativos.
- Conservación de valores nulos.
- Indicadores de calidad.
- Transformación completa.
- Integración de carga y análisis local.

Resultado observado:

```text
10 passed in 1.15s
```
## Ejecución mediante Docker

El proyecto permite ejecutar el pipeline dentro de un
contenedor Docker, sin instalar manualmente Python,
Pandas o DuckDB en el equipo anfitrión.

### Construir la imagen

```bash
docker build -t nyc-taxi-pipeline:1.0 .
```

### Ejecutar el pipeline (Windows CMD)

```cmd
if not exist output mkdir output
docker run --rm --mount "type=bind,source=%cd%\output,target=/app/output" nyc-taxi-pipeline:1.0
```

El contenedor utiliza almacenamiento local por defecto.

El archivo Parquet procesado queda disponible en el
directorio output/ del equipo anfitrión.

### Ejecutar pruebas dentro del contenedor

```bash
docker run --rm nyc-taxi-pipeline:1.0 python -m pytest -v
```

Resultado obtenido:

10 passed in 1.03s

### Rendimiento observado dentro de Docker

| Etapa | Tiempo |
|-------|-------:|
| Extracción | 30,02 s |
| Transformación | 9,15 s |
| Carga | 3,34 s |
| Análisis | 0,61 s |
| Tiempo total | 43,15 s |

Registros procesados: 3.724.888.


## Integración continua

El repositorio incluye una configuración de GitHub
Actions para ejecutar las pruebas automáticamente
en entornos Windows y Linux.

La ejecución remota del workflow está pendiente
de verificación mediante GitHub.

## Próximas mejoras

- Orquestación mediante Apache Airflow.
- Persistencia de logs y monitoreo.
- Validaciones adicionales de calidad de datos.
- Análisis de valores extremos.
- Dashboard interactivo en Power BI.

## Autor

José Díaz Orellana

Analista Programador titulado de INACAP,
orientado a Data Engineering y Data Analytics.
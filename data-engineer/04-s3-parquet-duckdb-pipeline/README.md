# 🚕 S3 Parquet & DuckDB Data Pipeline

## Proyecto 05 — Data Engineering & Data Analytics

Pipeline de datos desarrollado en **Python, DuckDB y Pandas** para trabajar con un dataset de viajes de taxi almacenado en formato **Parquet** en **Amazon S3**.

El proyecto utiliza **DuckDB** para consultar directamente el archivo Parquet almacenado en S3, realizar transformaciones mediante Pandas y ejecutar consultas analíticas sobre los datos.

El flujo principal del proyecto es:

```text
Amazon S3
    │
    ▼
Parquet
    │
    ▼
DuckDB
    │
    ▼
Extract
    │
    ▼
Pandas
    │
    ▼
Data Quality
    │
    ▼
Transform
    │
    ▼
Analytics

🎯 Objetivo
Construir un pipeline orientado al procesamiento y análisis de datos en formato Parquet, utilizando Amazon S3 como almacenamiento de objetos y DuckDB como motor analítico.
El proyecto permite practicar conceptos de Data Engineering y Data Analytics relacionados con:
- Lectura de archivos Parquet.
- Acceso a datos almacenados en Amazon S3.
- Uso de DuckDB.
- Procesamiento de datos con Pandas.
- Validación de estructura de datos.
- Conversión de tipos.
- Limpieza de datos.
- Eliminación de registros duplicados.
- Eliminación de registros con valores nulos.
- Feature Engineering.
- Consultas analíticas sobre archivos Parquet.
- Análisis mediante SQL.
- Pruebas automatizadas con Pytest.
- Ejecución mediante Docker.
🏗️ Arquitectura
                    Amazon S3
                         │
                         ▼
                yellow_tripdata
                 2026-01.parquet
                         │
                         ▼
                  ┌───────────┐
                  │  DuckDB   │
                  │  httpfs   │
                  └─────┬─────┘
                        │
                        ▼
                     Extract
                        │
                        ▼
                      Pandas
                        │
                        ▼
                   Data Quality
                        │
                        ▼
                    Transform
                        │
               ┌────────┴────────┐
               │                 │
               ▼                 ▼
           Limpieza       Feature Engineering
               │                 │
               └────────┬────────┘
                        │
                        ▼
                    Analytics
                        │
                        ▼
                     DuckDB

🧰 Tecnologías
Tecnología	Uso
Python 3.11	Desarrollo del pipeline
Pandas	Procesamiento y transformación de datos
DuckDB	Motor analítico
Parquet	Formato de almacenamiento columnar
Amazon S3	Almacenamiento de objetos
boto3	Integración con servicios AWS
SQL	Consultas analíticas
Pytest	Pruebas automatizadas
Docker	Ejecución reproducible


📂 Estructura del proyecto
05-s3-parquet-duckdb-pipeline/
│
├── output/
│   └── .gitkeep
│
├── src/
│   ├── analytics.py
│   ├── extract.py
│   ├── output.py
│   └── transform.py
│
├── tests/
│   └── test_analytics.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── pytest.ini
├── requirements.txt
└── run_pipeline.py

☁️ Fuente de datos
El pipeline utiliza un archivo Parquet almacenado en Amazon S3:
yellow_tripdata_2026-01.parquet

La ruta utilizada por el proyecto es:
s3://portfolio-data-engineering-jose-2026/yellow_tripdata_2026-01.parquet

El archivo contiene información relacionada con viajes de taxi, incluyendo:
- Proveedor del servicio.
- Fecha y hora de recogida.
- Fecha y hora de llegada.
- Cantidad de pasajeros.
- Distancia del viaje.
- Código de tarifa.
- Ubicación de origen.
- Ubicación de destino.
- Método de pago.
- Tarifa.
- Propina.
- Peajes.
- Impuestos.
- Importe total.
- Recargos.
🔄 Etapas del Pipeline
1. Extract
El módulo src/extract.py se encarga de establecer la conexión con DuckDB y configurar el acceso al archivo Parquet almacenado en Amazon S3.
Para permitir la lectura desde S3 se utiliza la extensión:
httpfs

DuckDB utiliza read_parquet() para consultar directamente el archivo almacenado.
El resultado de la extracción se convierte en un:
pandas.DataFrame

para continuar con las siguientes etapas del pipeline.
2. Data Quality y Transform
El módulo src/transform.py contiene las validaciones y transformaciones aplicadas al dataset.
Antes de realizar la transformación se verifica que existan las columnas requeridas.
Columnas requeridas
VendorID
tpep_pickup_datetime
tpep_dropoff_datetime
passenger_count
trip_distance
RatecodeID
store_and_fwd_flag
PULocationID
DOLocationID
payment_type
fare_amount
extra
mta_tax
tip_amount
tolls_amount
improvement_surcharge
total_amount
congestion_surcharge
Airport_fee
cbd_congestion_fee

Si alguna columna requerida no existe, el pipeline genera un error indicando las columnas faltantes.
🔄 Conversión de tipos
Las columnas:
tpep_pickup_datetime
tpep_dropoff_datetime

son convertidas a formato fecha mediante pandas.to_datetime().
Las columnas numéricas son convertidas mediante pandas.to_numeric().
Entre ellas:
passenger_count
RatecodeID
PULocationID
DOLocationID
payment_type
trip_distance
fare_amount
extra
mta_tax
tip_amount
tolls_amount
improvement_surcharge
total_amount
congestion_surcharge
Airport_fee
cbd_congestion_fee

Los valores que no pueden convertirse correctamente son tratados como valores nulos.
🧹 Limpieza de datos
Durante la transformación se realizan las siguientes operaciones:
- Eliminación de registros duplicados.
- Eliminación de registros con valores nulos en las columnas requeridas.
- Conversión de columnas de fecha.
- Conversión de columnas numéricas.
- Validación de estructura del dataset.
🧮 Feature Engineering
El pipeline genera variables derivadas para facilitar el análisis posterior.
Proveedor
La columna:
VendorID

se transforma en:
Vendor_Name

utilizando una clasificación de proveedores.
Tipo de tarifa
La columna:
RatecodeID

se transforma en:
Ratecode_Description

permitiendo trabajar con una descripción semántica del código de tarifa.
Store and Forward
La columna:
store_and_fwd_flag

se transforma en:
StoreAndFwd_Description

permitiendo identificar si el viaje corresponde a un registro almacenado y posteriormente enviado.
Método de pago
La columna:
payment_type

se transforma en:
PaymentType_Description

permitiendo trabajar con una descripción del método de pago.
📊 3. Analytics
El módulo:
src/analytics.py

utiliza DuckDB para ejecutar consultas analíticas directamente sobre el archivo Parquet almacenado en Amazon S3.
Esto permite realizar análisis sobre los datos sin necesidad de cargar previamente todo el dataset en una base de datos tradicional.
🚕 Viajes por proveedor
La función:
viajes_por_proveedor()

calcula la cantidad de viajes agrupados por:
VendorID

La consulta utiliza:
SELECT
    VendorID,
    COUNT(*) AS cantidad_viajes
FROM read_parquet(...)
GROUP BY VendorID;

📏 Distancia promedio por proveedor
La función:
distancia_promedio_por_proveedor()

calcula la distancia promedio de los viajes agrupada por:
VendorID

utilizando la columna:
trip_distance

💳 Ingresos por método de pago
La función:
ingreso_metodo_de_pago()

agrupa los registros según:
payment_type

y calcula:
- Cantidad de viajes.
- Monto acumulado.
Utiliza las métricas:
COUNT(*)
SUM(total_amount)

📈 Resumen general
La función:
resumen_general()

genera un resumen general del dataset mediante:
total_viajes
distancia_promedio
ingresos_totales
tarifa_promedio

Las métricas se calculan mediante:
COUNT(*)
AVG(trip_distance)
SUM(total_amount)
AVG(total_amount)

🧪 Pruebas automatizadas
El proyecto utiliza Pytest para validar las consultas analíticas implementadas en DuckDB.
Las pruebas se encuentran en:
tests/test_analytics.py

Se validan las siguientes funciones:
viajes_por_proveedor()
distancia_promedio_por_proveedor()
ingreso_metodo_de_pago()
resumen_general()

Para ejecutar las pruebas:
python -m pytest tests -v

La configuración de Pytest se encuentra en:
pytest.ini

▶️ Ejecución del Pipeline
El pipeline principal se encuentra en:
run_pipeline.py

Para ejecutar el proyecto localmente:
python run_pipeline.py

El flujo principal ejecuta las etapas de:
[1/2] Extract
[2/2] Transform

Durante la ejecución se muestran mensajes relacionados con la extracción y transformación de los datos.
🐳 Ejecución con Docker
El proyecto incluye un Dockerfile basado en:
python:3.11-slim

La imagen instala las dependencias definidas en:
requirements.txt

y copia los módulos necesarios para ejecutar el pipeline.
Para construir la imagen:
docker build -t s3-parquet-duckdb-pipeline .

Para ejecutar el contenedor:
docker run --rm s3-parquet-duckdb-pipeline

📦 Dependencias
Las principales dependencias utilizadas por el proyecto son:
duckdb
pandas
boto3
pytest

Estas dependencias se encuentran definidas en:
requirements.txt

📁 Output
El proyecto contiene el directorio:
output/

Actualmente contiene:
.gitkeep

El módulo:
src/output.py

contiene una función para guardar DataFrames como archivos CSV.
La función crea el directorio output/ cuando es necesario.
Actualmente esta función no forma parte del flujo principal ejecutado por run_pipeline.py.
☁️ Arquitectura de almacenamiento
El proyecto utiliza una arquitectura basada en almacenamiento de objetos y procesamiento analítico:
                Amazon S3
                    │
                    ▼
              Archivo Parquet
                    │
                    ▼
                 DuckDB
                    │
           ┌────────┴────────┐
           │                 │
           ▼                 ▼
       Consultas          DataFrame
       analíticas          Pandas
           │                 │
           ▼                 ▼
        Métricas       Transformación

Una característica importante del proyecto es que DuckDB puede consultar directamente archivos Parquet almacenados en S3 mediante read_parquet().
📊 Formato Parquet
El proyecto utiliza Parquet como formato de almacenamiento.
Parquet es un formato columnar orientado al procesamiento analítico.
En este proyecto se utiliza junto con DuckDB para realizar consultas directamente sobre el archivo almacenado en Amazon S3.
🔎 Consultas sobre datos en S3
DuckDB permite consultar directamente el archivo:
s3://portfolio-data-engineering-jose-2026/yellow_tripdata_2026-01.parquet

mediante consultas SQL utilizando:
SELECT *
FROM read_parquet('s3://...');

Esto permite trabajar con SQL sobre los datos almacenados en S3 sin necesidad de importar previamente todo el archivo a una base de datos tradicional.
📚 Conceptos de Data Engineering aplicados
Este proyecto permite demostrar conocimientos prácticos en:
- Data Engineering.
- Data Analytics.
- ETL.
- Data Quality.
- Data Cleaning.
- Data Transformation.
- Feature Engineering.
- Amazon S3.
- Parquet.
- DuckDB.
- Pandas.
- SQL.
- Procesamiento de datos.
- Análisis de datasets.
- Testing.
- Docker.
- Python modular.
🎯 Competencias demostradas
El proyecto integra diferentes componentes de una arquitectura de datos:
Cloud Storage
      │
      ▼
Amazon S3
      │
      ▼
Parquet
      │
      ▼
DuckDB
      │
      ▼
Data Processing
      │
      ▼
Pandas
      │
      ▼
Data Quality
      │
      ▼
Transformaciones
      │
      ▼
SQL Analytics

El proyecto demuestra el uso de almacenamiento cloud, formato columnar y un motor analítico para consultar y procesar datos.
⚠️ Limitaciones actuales
El proyecto está orientado a aprendizaje y portfolio.
Actualmente:
- El pipeline utiliza un archivo Parquet específico.
- La ruta del archivo S3 está definida en el código.
- El flujo principal ejecuta las etapas de Extract y Transform.
- Las consultas analíticas trabajan directamente sobre el archivo Parquet.
- La función de generación de CSV existe, pero todavía no está integrada al flujo principal.
- No existe procesamiento incremental.
- No existe un sistema de monitoreo.
- No existe un Data Warehouse integrado.
- No existe una etapa de orquestación.
🚀 Posibles mejoras futuras
Algunas mejoras que podrían incorporarse posteriormente:
- Parametrizar la ruta de S3.
- Separar configuración y parámetros del pipeline.
- Incorporar variables de entorno para configuración.
- Incorporar validaciones adicionales de Data Quality.
- Generar archivos Parquet procesados.
- Incorporar particionamiento de datos.
- Implementar cargas incrementales.
- Agregar más consultas analíticas.
- Integrar un Data Warehouse.
- Crear un dashboard con Power BI.
- Incorporar orquestación con Airflow o Prefect.
- Mejorar el sistema de logging.
- Incorporar monitoreo.
- Automatizar mediante CI/CD.
- Aumentar la cobertura de pruebas.
🧠 Evolución del proyecto
Este proyecto representa una evolución respecto a pipelines basados únicamente en archivos CSV y bases de datos locales.
El flujo incorpora:
Archivo Parquet
      ↓
Amazon S3
      ↓
DuckDB
      ↓
Pandas
      ↓
Data Quality
      ↓
Transformaciones
      ↓
SQL Analytics

De esta manera se incorporan conceptos relacionados con almacenamiento cloud, formatos columnares y procesamiento analítico.
📌 Lugar dentro del Portfolio
Este proyecto forma parte del portfolio de Data Engineering y complementa otros proyectos orientados a:
- Procesamiento de archivos.
- APIs.
- Data Quality.
- Bases de datos.
- Cloud Storage.
- Procesamiento analítico.
- SQL.
El objetivo es demostrar progresivamente el uso de diferentes tecnologías y arquitecturas utilizadas en proyectos de datos.
👨‍💻 Autor
Proyecto desarrollado como parte de mi portfolio de Data Engineering.
JoseDiaz24-p / Portafolio-Data
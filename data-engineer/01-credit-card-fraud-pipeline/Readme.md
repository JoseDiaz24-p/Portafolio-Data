# 💳 Credit Card Fraud Detection Pipeline

## Proyecto 01 — Data Engineering

Pipeline ETL desarrollado en **Python y Pandas** para procesar transacciones financieras, aplicar controles de **Data Quality**, generar variables derivadas y almacenar los datos procesados en **SQLite** para su posterior análisis mediante SQL.

El proyecto implementa un flujo de procesamiento de datos:

Extract → Transform → Load → Analytics

🎯 Objetivo
Construir un pipeline de datos reproducible capaz de procesar información de transacciones bancarias y aplicar validaciones básicas de calidad antes de almacenar los datos para su análisis.
El pipeline permite practicar conceptos fundamentales de Data Engineering, incluyendo:
- Extracción de datos desde archivos CSV.
- Validación de estructura y tipos de datos.
- Detección de registros duplicados.
- Detección de valores nulos.
- Validación de valores de fraude.
- Validación de montos.
- Limpieza de datos.
- Feature Engineering.
- Carga de datos en SQLite.
- Creación de vistas analíticas mediante SQL.
- Ejecución mediante Docker.
- Pruebas automatizadas con Pytest.
🏗️ Arquitectura
                 ┌─────────────────────┐
                 │   credit_card.csv   │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │       Extract       │
                 │       Pandas        │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │      Transform      │
                 │   Data Quality      │
                 │ Feature Engineering │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │        Load         │
                 │       SQLite        │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │      Analytics      │
                 │        SQL          │
                 └─────────────────────┘

🧰 Tecnologías
Tecnología	Uso
Python 3.11+	Desarrollo del pipeline
Pandas	Procesamiento y transformación de datos
SQLite	Almacenamiento de datos
SQL	Consultas y vistas analíticas
Pytest	Pruebas automatizadas
Docker	Ejecución reproducible


📂 Estructura del proyecto
01-credit-card-fraud-pipeline/
│
├── data/
│   └── credit_card.csv
│
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── analytics.py
│
├── tests/
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_load.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── run_pipeline.py
└── Readme.md

🔄 Etapas del Pipeline
1. Extract
El módulo extract.py se encarga de leer el archivo CSV que contiene las transacciones.
Durante esta etapa se valida que el dataset exista antes de comenzar el procesamiento.
El pipeline registra la cantidad de registros extraídos.
Ejemplo:
[1/3] Extrayendo datos desde: data/credit_card.csv
-> Registros extraídos: 10,000

2. Transform
El módulo transform.py realiza la limpieza y transformación de los datos.
Validaciones realizadas
Se verifican las siguientes condiciones:
- Columnas requeridas.
- Tipos numéricos.
- Registros duplicados.
- Valores nulos.
- Valores inválidos en is_fraud.
- Montos menores o iguales a cero.
Las columnas principales utilizadas son:
transaction_id
amount
is_fraud
merchant_category

Limpieza
Durante el proceso se eliminan:
- Transacciones duplicadas.
- Registros con valores nulos en columnas requeridas.
- Identificadores de transacción vacíos.
- Valores inválidos de is_fraud.
- Montos menores o iguales a cero.
🧮 Feature Engineering
El pipeline genera variables derivadas para facilitar el análisis posterior.
rango_monto
Las transacciones se clasifican según su monto:
Bajo (0-50)
Medio (50-200)
Alto (200-1000)
Crítico (>1000)

tipo_transaccion
Se genera una clasificación a partir de is_fraud:
0 → Legítima
1 → Fraude

🗄️ Load
El módulo load.py carga los datos procesados en una base de datos SQLite.
La tabla principal generada es:
transacciones_bancarias

Además, se crean vistas SQL para facilitar el análisis.
v_resumen_categoria
Permite analizar:
- Total de operaciones.
- Total de fraudes.
- Tasa de fraude.
- Ticket promedio.
- Total defraudado.
Agrupado por:
merchant_category

v_resumen_riesgo
Permite analizar:
- Total de transacciones.
- Casos de fraude.
- Tasa de fraude.
- Monto promedio.
- Monto total defraudado.
Agrupado por:
rango_monto

📊 Ejecución del Pipeline
Para ejecutar el pipeline localmente:
python run_pipeline.py

El pipeline muestra en consola las diferentes etapas del procesamiento.
Ejemplo de ejecución:
Iniciando pipeline de fraude...

[1/3] Extrayendo datos desde: data/credit_card.csv
-> Registros extraídos: 10,000

[2/3] Limpiando y transformando datos
-> Duplicados detectados: 0
-> Registros con valores nulos: 0
-> Valores is_fraud inválidos: 0
-> Montos inválidos: 1
-> Registros eliminados durante la limpieza: 1
-> Registros procesados: 9,999

[3/3] Cargando datos en SQLite
-> Tabla y vistas analíticas creadas correctamente.

Pipeline de fraude ejecutado exitosamente.

🧪 Pruebas
El proyecto utiliza Pytest para validar las principales etapas del pipeline.
Ejecutar:
python -m pytest tests -v

Las pruebas cubren los módulos de:
Extract
Transform
Load

🐳 Ejecución con Docker
El proyecto incluye Dockerfile y docker-compose.yml para ejecutar el pipeline dentro de un contenedor.
Construir y ejecutar:
docker compose up --build

El contenedor ejecuta:
run_pipeline.py

📈 Resultados de una ejecución
En una ejecución reciente del pipeline se procesaron:
Registros extraídos: 10,000
Registros procesados: 9,999
Registros eliminados: 1

El registro eliminado correspondió a un monto inválido.
Las vistas generadas permiten analizar la distribución del fraude por:
- Categoría de comercio.
- Rango de monto.
📚 Conceptos de Data Engineering aplicados
Este proyecto permite demostrar conocimientos prácticos en:
- ETL.
- Data Quality.
- Data Cleaning.
- Feature Engineering.
- Procesamiento con Pandas.
- SQL.
- SQLite.
- Data Validation.
- Testing.
- Docker.
- Estructuración modular de pipelines.
🚀 Próximas mejoras
Posibles mejoras futuras del proyecto:
- Incorporar logging estructurado.
- Agregar más validaciones de calidad.
- Incorporar métricas adicionales.
- Automatizar la ejecución mediante CI/CD.
- Incorporar almacenamiento en una base de datos cloud.
- Añadir una capa de visualización para los resultados analíticos.
👨‍💻 Autor
Proyecto desarrollado como parte de mi portfolio de Data Engineering.
GitHub: JoseDiaz24-p / Portafolio-Data
# 🏢 Data Warehouse with BigQuery

## Proyecto 06 — Data Engineering

Pipeline de **Data Warehouse** desarrollado en **Python, Pandas y Google BigQuery** para procesar un dataset de ventas minoristas, transformar los datos y construir un modelo dimensional compuesto por tablas de dimensiones y una tabla de hechos.

El proyecto utiliza como fuente el archivo `Online Retail.xlsx` y construye un modelo analítico orientado a consultas SQL y visualización mediante Power BI.

El flujo principal del proyecto es:

```text
Online Retail.xlsx
        │
        ▼
     Extract
        │
        ▼
   Data Quality
        │
        ▼
    Transform
        │
        ▼
  Dimensiones
        │
        ▼
   Fact Table
        │
        ▼
    BigQuery
        │
        ▼
 SQL Analytics
        │
        ▼
    Power BI

🎯 Objetivo
Construir un Data Warehouse en Google BigQuery a partir de un dataset de operaciones de venta minorista.
El pipeline permite practicar conceptos fundamentales de Data Engineering relacionados con:
- Extracción de datos desde Excel.
- Validación de estructura de datos.
- Limpieza y transformación de datos.
- Conversión de tipos.
- Análisis de calidad de datos.
- Identificación de cancelaciones.
- Creación de dimensiones.
- Creación de una tabla de hechos.
- Modelado dimensional.
- Carga de datos en BigQuery.
- Definición de esquemas mediante google-cloud-bigquery.
- Consultas analíticas mediante SQL.
- Pruebas automatizadas con Pytest.
- Visualización mediante Power BI.
- Ejecución mediante Docker.
🏗️ Arquitectura
                    Online Retail.xlsx
                           │
                           ▼
                    ┌─────────────┐
                    │   Extract   │
                    │   Pandas    │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ Data Quality│
                    │ Validation  │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  Transform  │
                    │   Pandas    │
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
              ▼            ▼            ▼
        dim_product  dim_customer  dim_date
              │            │            │
              └────────────┼────────────┘
                           │
                     dim_country
                           │
                           ▼
                    ┌─────────────┐
                    │ fact_sales  │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  BigQuery   │
                    │ Data        │
                    │ Warehouse   │
                    └──────┬──────┘
                           │
                           ▼
                     SQL Analytics
                           │
                           ▼
                        Power BI

🧰 Tecnologías
Tecnología	Uso
Python 3.11	Desarrollo del pipeline
Pandas	Extracción, limpieza y transformación
NumPy	Generación de variables derivadas
OpenPyXL	Lectura del archivo Excel
PyArrow	Soporte para procesamiento de datos
Google BigQuery	Data Warehouse
google-cloud-bigquery	Conexión y carga hacia BigQuery
pandas-gbq	Integración de Pandas con BigQuery
SQL	Consultas analíticas
Pytest	Pruebas automatizadas
Docker	Ejecución reproducible
Power BI	Visualización y análisis


📂 Estructura del proyecto
06-Data-Warehouse-BigQuery/
│
├── data/
│   └── Online Retail.xlsx
│
├── sql/
│   ├── 01_kpis_generales.sql
│   ├── 02_ventas_por_pais.sql
│   ├── 03_ventas_mensuales.sql
│   ├── 04_top_productos.sql
│   ├── 05_top_clientes.sql
│   ├── 06_cancelaciones.sql
│   └── 07_ventas_vs_cancelaciones.sql
│
├── src/
│   ├── extract.py
│   ├── loader.py
│   ├── schema.py
│   └── transform.py
│
├── tests/
│   ├── test_extract.py
│   ├── test_loader.py
│   └── test_transform.py
│
├── Data-Warehouse-BigQuery.pbix
├── Dockerfile
├── pytest.ini
├── requirements.txt
├── run_pipeline.py
└── README.md

📥 1. Extract
El módulo src/extract.py se encarga de extraer los datos desde:
data/Online Retail.xlsx

La ruta del dataset se construye automáticamente a partir de la ubicación del proyecto.
Antes de realizar la extracción se verifica que el archivo exista.
Si el archivo no se encuentra, el pipeline genera un FileNotFoundError.
La extracción utiliza:
pd.read_excel()


para cargar el dataset en un DataFrame.
Durante la ejecución se muestra la cantidad de registros extraídos.
Ejemplo:
Extrayendo Datos Desde: data/Online Retail.xlsx
-> Registros extraídos: 541,909

🧹 2. Data Quality y Transform
El módulo:
src/transform.py

contiene las funciones relacionadas con la validación, limpieza, enriquecimiento y construcción del modelo dimensional.
La transformación comienza verificando que el dataset contenga las columnas requeridas.
📋 Columnas requeridas
InvoiceNo
StockCode
Description
Quantity
InvoiceDate
UnitPrice
CustomerID
Country

Si alguna de estas columnas no existe, el proceso genera un error indicando cuáles columnas faltan.
🔄 Conversión de tipos
Durante la limpieza se realizan conversiones de tipos.
InvoiceNo
Se convierte a tipo string y se eliminan espacios innecesarios.
df["InvoiceNo"] = (    df["InvoiceNo"]    .astype("string")    .str.strip())


InvoiceDate
La fecha de factura se convierte mediante:
pd.to_datetime()


Los valores que no pueden convertirse correctamente son tratados como valores nulos.
Quantity
Se convierte a tipo numérico mediante:
pd.to_numeric()


UnitPrice
También se convierte a tipo numérico mediante:
pd.to_numeric()


🔎 Análisis de calidad de datos
El proyecto incluye una función específica para analizar la calidad del dataset:
analizar_calidad_datos()

Esta función permite revisar diferentes características del dataset antes de construir el modelo dimensional.
Entre los controles realizados se encuentran:
- Duplicados exactos.
- CustomerID nulos.
- Description nulas.
- Quantity negativos.
- UnitPrice igual a cero.
- UnitPrice negativos.
- Quantity negativa según tipo de factura.
- Registros con UnitPrice igual a cero.
- CustomerID faltantes.
- Description faltantes.
- Duplicados según tipo de factura.
- Registros con UnitPrice negativo.
El objetivo de esta etapa es comprender la estructura y las particularidades del dataset antes de construir las tablas analíticas.
🔄 Clasificación de transacciones
El pipeline genera una nueva columna:
InvoiceNo_Tipo

Esta variable permite clasificar las facturas según el contenido de InvoiceNo.
La lógica utilizada es:
InvoiceNo comienza con "C"
        │
        ├── Sí → Cancelacion
        │
        └── No → Venta Normal

La transformación se realiza mediante:
np.where()


El resultado permite distinguir posteriormente las ventas normales de las cancelaciones en las consultas analíticas.
🏗️ 3. Modelo Dimensional
Después de transformar los datos, el pipeline construye un modelo dimensional.
El modelo está compuesto por:
dim_product
dim_customer
dim_date
dim_country
fact_sales

La estructura permite separar las dimensiones descriptivas de los datos transaccionales almacenados en la tabla de hechos.
📦 Dimensión de productos
La función:
crear_dim_product()

construye la dimensión de productos.
La dimensión contiene información asociada a:
StockCode
Description_Principal
Description_Completa

También se genera:
product_key

como identificador de la dimensión.
El proyecto valida que StockCode sea único dentro de la dimensión.
La dimensión se utiliza posteriormente para relacionar los productos con fact_sales.
👤 Dimensión de clientes
La función:
crear_dim_customer()

construye la dimensión de clientes.
La dimensión utiliza:
customer_key
CustomerID

El campo:
customer_key

funciona como clave de la dimensión.
El proyecto valida que:
customer_key

sea único y que:
CustomerID

también sea único.
La prueba automatizada actual valida:
4,372 clientes

📅 Dimensión de fechas
La función:
crear_dim_date()

construye una dimensión de fechas a partir de:
InvoiceDate

La dimensión contiene:
date_key
date
year
month
month_name
day
day_of_week

Estas columnas permiten realizar análisis temporales mediante SQL.
El proyecto valida que:
date_key

sea único y que:
date

también sea único.
La prueba automatizada actual valida:
305 fechas

🌎 Dimensión de países
La función:
crear_dim_country()

construye la dimensión de países.
La dimensión contiene:
country_key
Country

El proyecto valida que ambas columnas mantengan valores únicos dentro de la dimensión.
La prueba automatizada actual valida:
38 países

💰 4. Fact Table
La función:
crear_fact_sales()

construye la tabla de hechos:
fact_sales

La tabla representa las líneas de las transacciones y contiene las claves necesarias para relacionarse con las dimensiones.
Columnas principales
InvoiceNo
product_key
customer_key
date_key
country_key
Quantity
UnitPrice
total_amount

🧮 Total de la venta
El campo:
total_amount

representa el importe calculado para cada línea de venta.
La tabla de hechos mantiene las claves:
product_key
customer_key
date_key
country_key

para relacionar cada registro con sus dimensiones correspondientes.
🗄️ 5. BigQuery
El módulo:
src/loader.py

se encarga de establecer la conexión con Google BigQuery y cargar los DataFrames.
La conexión utiliza:
bigquery.Client()


El proyecto utiliza:
PROJECT_ID = data-engenieer
DATASET_ID = online_retail_dw

Por lo tanto, las tablas se cargan dentro del dataset:
data-engenieer.online_retail_dw

📊 Tablas del Data Warehouse
El pipeline crea y carga las siguientes tablas:
data-engenieer.online_retail_dw.dim_product

data-engenieer.online_retail_dw.dim_customer

data-engenieer.online_retail_dw.dim_date

data-engenieer.online_retail_dw.dim_country

data-engenieer.online_retail_dw.fact_sales

🧱 Esquemas de BigQuery
El módulo:
src/schema.py

define los esquemas utilizados durante la carga.
Se definen esquemas independientes para:
DIM_PRODUCT_SCHEMA
DIM_CUSTOMER_SCHEMA
DIM_DATE_SCHEMA
DIM_COUNTRY_SCHEMA
FACT_SALES_SCHEMA

Esto permite especificar los tipos y modos de los campos antes de cargar los DataFrames en BigQuery.
🔁 Estrategia de carga
El proyecto utiliza:
WRITE_TRUNCATE

durante la carga de las tablas.
Esto significa que cada ejecución reemplaza el contenido existente de las tablas correspondientes con los datos procesados durante la ejecución actual.
La carga se realiza mediante:
client.load_table_from_dataframe()


y el pipeline espera la finalización del job mediante:
job.result()


📈 6. Analytics SQL
El proyecto incluye una carpeta:
sql/

con consultas destinadas al análisis del Data Warehouse.
Las consultas trabajan directamente sobre las tablas almacenadas en BigQuery.
1. KPIs generales
Archivo:
sql/01_kpis_generales.sql

Calcula:
- Total de registros.
- Cantidad de facturas.
- Ventas totales.
- Unidades totales.
Las métricas principales son:
COUNT(*)
COUNT(DISTINCT InvoiceNo)
SUM(total_amount)
SUM(Quantity)

2. Ventas por país
Archivo:
sql/02_ventas_por_pais.sql

Permite analizar las ventas agrupadas por:
Country

Obtiene:
- Cantidad de facturas.
- Unidades vendidas.
- Ventas totales.
La información se obtiene mediante una relación entre:
fact_sales

y:
dim_country

3. Ventas mensuales
Archivo:
sql/03_ventas_mensuales.sql

Permite analizar las ventas agrupadas por:
year
month
month_name

Obtiene:
- Facturas.
- Unidades vendidas.
- Ventas totales.
La consulta utiliza:
fact_sales

y:
dim_date

4. Top productos
Archivo:
sql/04_top_productos.sql

Permite identificar los productos con mayor volumen de unidades vendidas.
Obtiene:
- Código del producto.
- Descripción principal.
- Unidades vendidas.
- Ventas totales.
La consulta devuelve los primeros:
20 productos

ordenados por cantidad de unidades vendidas.
5. Top clientes
Archivo:
sql/05_top_clientes.sql

Permite analizar los clientes con mayor volumen de ventas.
Obtiene:
- CustomerID.
- Cantidad de facturas.
- Unidades compradas.
- Ventas totales.
La consulta devuelve los primeros:
20 clientes

ordenados por ventas totales.
6. Cancelaciones
Archivo:
sql/06_cancelaciones.sql

Permite analizar las facturas canceladas.
Se identifican las cancelaciones mediante:
InvoiceNo comienza con "C"

La consulta calcula:
- Facturas canceladas.
- Líneas canceladas.
- Unidades canceladas.
- Impacto total de las cancelaciones.
7. Ventas vs cancelaciones
Archivo:
sql/07_ventas_vs_cancelaciones.sql

Compara las transacciones según:
Venta Normal
Cancelacion

Obtiene:
- Facturas.
- Líneas.
- Unidades.
- Importe.
La clasificación se realiza mediante:
CASE
    WHEN STARTS_WITH(InvoiceNo, 'C')
        THEN 'Cancelacion'
    ELSE 'Venta Normal'
END

📊 7. Power BI
El proyecto incluye el archivo:
Data-Warehouse-BigQuery.pbix

Este archivo corresponde al componente de visualización del proyecto.
La intención del modelo es utilizar la información almacenada en BigQuery para construir análisis y visualizaciones sobre:
- Ventas.
- Productos.
- Clientes.
- Países.
- Fechas.
- Cancelaciones.
El archivo .pbix forma parte del proyecto y complementa la capa analítica SQL.
🧪 8. Pruebas automatizadas
El proyecto utiliza Pytest para validar las principales etapas del pipeline.
La configuración se encuentra en:
pytest.ini

con:
[pytest]
pythonpath = .
testpaths = tests

Las pruebas se encuentran en:
tests/

Test de extracción
Archivo:
tests/test_extract.py

La prueba ejecuta:
extract_data()

y verifica que el dataset pueda ser leído correctamente.
Test de transformación
Archivo:
tests/test_transform.py

Esta prueba valida diferentes componentes del pipeline.
Entre ellos:
- Transformación de los datos.
- Clasificación de cancelaciones.
- Clasificación de ventas normales.
- Creación de dim_product.
- Unicidad de productos.
- Creación de dim_customer.
- Unicidad de clientes.
- Cantidad esperada de clientes.
- Creación de dim_date.
- Unicidad de fechas.
- Cantidad esperada de fechas.
- Creación de dim_country.
- Unicidad de países.
- Cantidad esperada de países.
- Creación de fact_sales.
- Presencia de las claves dimensionales.
- Presencia de columnas de métricas.
Las validaciones actuales esperan:
dim_customer → 4,372 registros

dim_date → 305 registros

dim_country → 38 registros

fact_sales → 541,909 registros

Test de carga
Archivo:
tests/test_loader.py

Esta prueba utiliza:
google-cloud-bigquery

para crear un cliente de BigQuery y cargar la dimensión:
dim_product

en:
data-engenieer.online_retail_dw.dim_product

Por este motivo, esta prueba depende del acceso y configuración de Google Cloud BigQuery.
▶️ 9. Ejecución del Pipeline
El punto de entrada principal es:
run_pipeline.py

Para ejecutar el pipeline:
python run_pipeline.py

El flujo ejecuta:
1. Extract
2. Transform
3. Crear dimensiones
4. Crear fact_sales
5. Conectar con BigQuery
6. Cargar dimensiones
7. Cargar fact_sales

Durante la ejecución se muestran métricas como:
-> dim_product:  ...
-> dim_customer: ...
-> dim_date:     ...
-> dim_country:  ...
-> fact_sales:   ...

Posteriormente se cargan las tablas en BigQuery.
Al finalizar correctamente se muestra:
============================================================
PIPELINE COMPLETADO CORRECTAMENTE
============================================================

🐳 10. Ejecución con Docker
El proyecto incluye:
Dockerfile

La imagen utiliza:
python:3.11-slim

El contenedor instala las dependencias definidas en:
requirements.txt

y copia:
src/
tests/
run_pipeline.py
pytest.ini

El comando configurado como entrada del contenedor es:
python run_pipeline.py

Para construir la imagen:
docker build -t data-warehouse-bigquery .

Para ejecutar el contenedor:
docker run --rm data-warehouse-bigquery

La ejecución hacia BigQuery requiere que el entorno del contenedor tenga configuradas las credenciales necesarias para Google Cloud.
📦 11. Dependencias
Las dependencias principales del proyecto se encuentran en:
requirements.txt

Actualmente se utilizan:
pandas>=2.0,<3.0
openpyxl>=3.1
pyarrow>=17.0
google-cloud-bigquery>=3.25
pandas-gbq>=0.26.1
pytest>=8.0

📊 12. Dataset
El dataset utilizado por el proyecto es:
data/Online Retail.xlsx

El pipeline trabaja con:
541,909 registros

según las validaciones automatizadas incluidas en el proyecto.
Las columnas principales utilizadas son:
InvoiceNo
StockCode
Description
Quantity
InvoiceDate
UnitPrice
CustomerID
Country

El dataset representa información de operaciones de venta minorista y permite construir el modelo dimensional utilizado por el Data Warehouse.
🔐 13. Consideraciones de configuración
El pipeline utiliza Google BigQuery como plataforma de almacenamiento analítico.
El proyecto define:
PROJECT_ID = data-engenieer
DATASET_ID = online_retail_dw

Para ejecutar correctamente la carga hacia BigQuery es necesario disponer de las credenciales y permisos correspondientes en el entorno donde se ejecute el pipeline.
No se deben incluir credenciales de Google Cloud directamente dentro del repositorio.
🧠 14. Conceptos de Data Engineering aplicados
Este proyecto permite demostrar conocimientos prácticos en:
- ETL.
- Data Warehouse.
- Modelado dimensional.
- Tablas de dimensiones.
- Tabla de hechos.
- Data Quality.
- Data Cleaning.
- Data Transformation.
- Feature Engineering.
- Python.
- Pandas.
- NumPy.
- SQL.
- Google BigQuery.
- Cloud Data Warehouse.
- Data Modeling.
- Testing.
- Docker.
- Power BI.
- Análisis de datos.
🏛️ 15. Modelo dimensional
La arquitectura del Data Warehouse puede representarse de la siguiente manera:
                         dim_product
                              │
                              │
                              ▼
dim_customer ───────────► fact_sales ◄────────── dim_country
                              ▲
                              │
                              │
                         dim_date

La tabla:
fact_sales

actúa como tabla central y mantiene las claves que permiten relacionarla con las dimensiones.
Las dimensiones permiten analizar las transacciones desde diferentes perspectivas:
Producto
Cliente
Fecha
País

🔄 16. Flujo completo del proyecto
El proceso completo puede resumirse como:
                    Online Retail.xlsx
                           │
                           ▼
                    ┌─────────────┐
                    │   Extract   │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ Data Quality│
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  Transform  │
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        dim_product  dim_customer  dim_date
              │            │            │
              └────────────┼────────────┘
                           │
                     dim_country
                           │
                           ▼
                      fact_sales
                           │
                           ▼
                        BigQuery
                           │
                           ▼
                       SQL Views
                           │
                           ▼
                        Power BI

📈 17. Resultados del proyecto
El pipeline permite transformar un dataset transaccional en una estructura orientada al análisis.
A partir de los datos originales se construyen:
4 dimensiones

1 tabla de hechos

Las dimensiones generadas incluyen:
dim_product
dim_customer
dim_date
dim_country

y la tabla transaccional:
fact_sales

Las consultas SQL permiten obtener indicadores relacionados con:
- Ventas totales.
- Facturas.
- Unidades vendidas.
- Ventas por país.
- Ventas mensuales.
- Productos con mayor volumen de ventas.
- Clientes con mayor volumen de ventas.
- Cancelaciones.
- Comparación entre ventas y cancelaciones.
🚀 18. Posibles mejoras futuras
Algunas mejoras que podrían incorporarse posteriormente:
- Separar las credenciales y configuración de Google Cloud mediante variables de entorno.
- Incorporar una configuración externa para PROJECT_ID y DATASET_ID.
- Implementar cargas incrementales.
- Incorporar particionamiento de fact_sales por fecha.
- Incorporar clustering en BigQuery.
- Agregar validaciones de Data Quality más estrictas.
- Incorporar más pruebas automatizadas.
- Mejorar el tratamiento de clientes con CustomerID nulo.
- Incorporar logging estructurado.
- Automatizar la ejecución mediante CI/CD.
- Incorporar orquestación mediante Airflow o Prefect.
- Automatizar la actualización del dashboard de Power BI.
- Incorporar métricas adicionales al Data Warehouse.
- Crear tablas agregadas para mejorar determinadas consultas analíticas.
📚 19. Evolución dentro del Portfolio
Este proyecto representa una evolución respecto a los pipelines anteriores del portfolio.
Mientras proyectos anteriores se enfocan principalmente en:
Extract
Transform
Load

este proyecto incorpora además:
Data Warehouse
Modelado Dimensional
BigQuery
SQL Analytics
Power BI

El flujo evoluciona hacia una arquitectura orientada al análisis:
Data Source
    │
    ▼
ETL
    │
    ▼
Data Warehouse
    │
    ▼
SQL Analytics
    │
    ▼
Business Intelligence

👨‍💻 Autor
Proyecto desarrollado como parte de mi portfolio de Data Engineering.
JoseDiaz24-p / Portafolio-Data
```
# 💳 BNPL Data Pipeline

## Proyecto 02 — Data Engineering

Pipeline ETL desarrollado en **Python y Pandas** para procesar información de operaciones **Buy Now, Pay Later (BNPL)**, aplicar controles de **Data Quality**, realizar transformaciones y generar información analítica mediante **SQL y SQLite**.

El proyecto implementa un flujo de procesamiento de datos:

```text
Extract → Transform → Load → Analytics
```

---

## 🎯 Objetivo

Construir un pipeline de datos reproducible capaz de procesar información relacionada con operaciones BNPL, validar la calidad de los datos, aplicar transformaciones y generar información analítica para estudiar el comportamiento de los pagos y el riesgo de incumplimiento.

El proyecto permite practicar conceptos fundamentales de **Data Engineering**, incluyendo:

- Extracción de datos desde archivos CSV.
- Validación de estructura de datos.
- Conversión y validación de tipos.
- Data Quality.
- Detección de registros duplicados.
- Detección de valores nulos.
- Validación de edades.
- Validación de ingresos.
- Validación de montos de compra.
- Validación de Credit Score.
- Validación de estados de pago.
- Limpieza de datos.
- Feature Engineering.
- Carga de datos en SQLite.
- Creación de vistas analíticas mediante SQL.
- Generación de métricas de riesgo.
- Pruebas automatizadas con Pytest.
- Ejecución mediante Docker.
- Logging del procesamiento.

---

## 🏗️ Arquitectura

```text
                 ┌─────────────────────┐
                 │      bnpl.csv       │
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
                 │    Data Quality     │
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
```

---

## 🧰 Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.11+ | Desarrollo del pipeline |
| Pandas | Extracción, limpieza y transformación de datos |
| SQLite | Almacenamiento de datos |
| SQL | Consultas y generación de vistas analíticas |
| Pytest | Pruebas automatizadas |
| Docker | Ejecución reproducible del pipeline |

---

## 📂 Estructura del proyecto

```text
02-bnpl-data-pipeline/
│
├── data/
│   └── bnpl.csv
│
├── src/
│   ├── analytics.py
│   ├── extract.py
│   ├── load.py
│   └── transform.py
│
├── tests/
│   ├── test_extract.py
│   ├── test_load.py
│   └── test_transform.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── run_pipeline.py
└── README.md
```

---

## 🔄 Etapas del Pipeline

### 1. Extract

El módulo `src/extract.py` se encarga de cargar el dataset BNPL desde un archivo CSV.

Durante esta etapa se verifica que el archivo exista antes de comenzar el procesamiento y se registra la cantidad de registros extraídos.

El dataset contiene información relacionada con:

```text
Transaction_ID
Customer_Age
Gender
Annual_Income
Credit_Score
Purchase_Category
BNPL_Provider
Purchase_Amount
Repayment_Status
```

Ejemplo de ejecución:

```text
[1/3] Extrayendo datos desde: data/bnpl.csv
-> Registros extraídos: 50,000
```

---

# 🧹 2. Transform

El módulo `src/transform.py` se encarga de validar, limpiar y transformar los datos.

Antes de comenzar la transformación se verifica que todas las columnas requeridas estén presentes.

### Columnas requeridas

```text
Transaction_ID
Customer_Age
Gender
Annual_Income
Credit_Score
Purchase_Category
BNPL_Provider
Purchase_Amount
Repayment_Status
```

---

## 🔎 Data Quality

El pipeline realiza diferentes controles de calidad sobre los datos.

### Conversión de tipos

Las siguientes columnas son convertidas a tipos numéricos antes de realizar las validaciones:

```text
Customer_Age
Annual_Income
Credit_Score
Purchase_Amount
```

Los valores que no pueden convertirse correctamente son tratados como valores nulos durante el procesamiento.

---

### Registros duplicados

Se identifican transacciones duplicadas utilizando:

```text
Transaction_ID
```

Posteriormente se conserva únicamente el primer registro de cada transacción.

---

### Valores nulos

Se identifican registros que contienen valores nulos en las columnas requeridas.

Los registros con valores nulos son eliminados durante la limpieza.

---

### Edad

Se valida que la edad del cliente se encuentre dentro del rango:

```text
18 - 64 años
```

Los registros fuera de este rango son considerados inválidos.

---

### Ingresos

Se valida que:

```text
Annual_Income > 0
```

Los ingresos menores o iguales a cero son considerados inválidos.

---

### Monto de compra

Se valida que:

```text
Purchase_Amount > 0
```

Los montos menores o iguales a cero son considerados inválidos.

---

### Credit Score

Se valida que el puntaje de crédito se encuentre dentro del rango:

```text
300 - 849
```

Los valores fuera de este rango son considerados inválidos.

---

### Estado de pago

El pipeline acepta los siguientes estados:

```text
Paid On Time
Late Payment
Defaulted
```

Los valores diferentes a estos estados son considerados inválidos.

---

## 🧹 Limpieza de datos

Después de realizar las validaciones, se eliminan los registros que no cumplen con las reglas de calidad.

El proceso contempla:

- Eliminación de duplicados.
- Eliminación de registros con valores nulos.
- Eliminación de edades inválidas.
- Eliminación de ingresos inválidos.
- Eliminación de montos de compra inválidos.
- Eliminación de Credit Score inválidos.
- Eliminación de estados de pago inválidos.
- Eliminación de identificadores de transacción vacíos.

El pipeline registra la cantidad de registros eliminados y la cantidad final de registros procesados.

---

## 🧮 Feature Engineering

Durante la transformación se generan nuevas variables para facilitar el análisis posterior.

### `rango_edad`

Los clientes se clasifican según su edad:

```text
Joven (18-25)
Adulto Joven (26-40)
Adulto (41-60)
Senior (>60)
```

---

### `nivel_credito`

El `Credit_Score` se transforma en categorías:

```text
Bajo
Medio
Bueno
Excelente
```

Estas categorías permiten facilitar el análisis del comportamiento de pago según el nivel de crédito.

---

### `estado_pago`

El estado original de pago se normaliza a una representación semántica:

```text
Paid On Time → Al Día
Late Payment → Pago Tardío
Defaulted → Incumplimiento
```

---

# 🗄️ 3. Load

El módulo `src/load.py` se encarga de cargar los datos procesados en una base de datos SQLite.

La tabla principal generada es:

```text
clientes_credito
```

La tabla se reemplaza en cada ejecución del pipeline para mantener los datos procesados actualizados.

Además, se generan vistas SQL orientadas al análisis del riesgo de incumplimiento.

---

## 📊 Vistas analíticas

### `v_riesgo_por_edad`

Permite analizar el comportamiento de las operaciones agrupadas por rango de edad.

Incluye:

- Rango de edad.
- Total de operaciones.
- Total de incumplimientos.
- Tasa de incumplimiento.
- Compra promedio.

```text
rango_edad
total_clientes
total_incumplimientos
tasa_incumplimiento_porcentaje
compra_promedio
```

> **Nota:** aunque el campo se denomina `total_clientes` en la vista SQL, el valor corresponde al conteo de `Transaction_ID`, por lo que representa el total de operaciones y no clientes únicos.

---

### `v_riesgo_por_proveedor`

Permite analizar el comportamiento de las operaciones según el proveedor BNPL.

Incluye:

- Proveedor BNPL.
- Total de operaciones.
- Total de incumplimientos.
- Tasa de incumplimiento.
- Monto total de compras.

```text
proveedor_bnpl
total_operaciones
total_incumplimientos
tasa_incumplimiento_porcentaje
monto_total_compras
```

---

### `v_riesgo_por_categoria`

Permite analizar las operaciones según la categoría de compra.

Incluye:

- Categoría de compra.
- Total de operaciones.
- Total de incumplimientos.
- Tasa de incumplimiento.
- Compra promedio.
- Monto total de compras.

```text
categoria_compra
total_operaciones
total_incumplimientos
tasa_incumplimiento_porcentaje
compra_promedio
monto_total_compras
```

---

# 📈 Analytics

El proyecto incluye una etapa de análisis mediante SQL.

Las vistas generadas permiten estudiar el comportamiento de los incumplimientos desde diferentes dimensiones:

```text
                       clientes_credito
                              │
                ┌─────────────┼─────────────┐
                │             │             │
                ▼             ▼             ▼
             Por edad     Por proveedor  Por categoría
                │             │             │
                ▼             ▼             ▼
          Tasa de        Tasa de       Tasa de
       incumplimiento  incumplimiento incumplimiento
```

El análisis permite obtener información agregada sobre:

- Volumen de operaciones.
- Incumplimientos.
- Tasas de incumplimiento.
- Montos de compra.
- Comportamiento por edad.
- Comportamiento por proveedor.
- Comportamiento por categoría.

---

# ▶️ Ejecución del Pipeline

Para ejecutar el pipeline localmente:

```bash
python run_pipeline.py
```

El pipeline ejecuta las siguientes etapas:

```text
[1/3] Extract
[2/3] Transform
[3/3] Load
```

Durante la ejecución se muestran métricas de calidad y procesamiento.

Ejemplo:

```text
Iniciando pipeline BNPL...

[1/3] Extrayendo datos
-> Registros extraídos: 50,000

[2/3] Validando, limpiando y transformando datos BNPL...
-> Duplicados detectados: 0
-> Registros con valores nulos: 0
-> Edades inválidas: 0
-> Ingresos inválidos: 0
-> Montos de compra inválidos: 0
-> Credit Score inválidos: 0
-> Estados de pago inválidos: 0

[3/3] Cargando datos en SQLite...

-> Tabla 'clientes_credito' y vistas analíticas creadas correctamente.
```

Los valores exactos pueden variar dependiendo del contenido del dataset utilizado.

---

# 🧪 Pruebas automatizadas

El proyecto utiliza **Pytest** para validar las principales etapas del pipeline.

Ejecutar las pruebas:

```bash
python -m pytest tests -v
```

Las pruebas cubren:

### Extract

- Validación de la carga del archivo CSV.

### Transform

Validación de:

- Edades inválidas.
- Duplicados.
- Montos inválidos.
- Credit Score inválido.
- Columnas derivadas.
- Normalización del estado de pago.

### Load

Validación de:

- Creación de la tabla.
- Creación de las vistas analíticas.

### Resultado actual

```text
8 passed
```

La ejecución actual del proyecto cuenta con **8 pruebas automatizadas aprobadas**.

---

# 🐳 Ejecución con Docker

El proyecto incluye:

```text
Dockerfile
docker-compose.yml
```

para permitir una ejecución reproducible del pipeline.

### Construir la imagen

```bash
docker compose build
```

### Ejecutar el pipeline

```bash
docker compose up
```

También es posible reconstruir la imagen desde cero:

```bash
docker compose build --no-cache
```

El contenedor utiliza una imagen basada en:

```text
python:3.11-slim
```

---

# 📊 Dataset

El dataset utilizado se encuentra en:

```text
data/bnpl.csv
```

La versión utilizada para las pruebas de ejecución contiene:

```text
50,000 registros
```

Las principales variables representan información relacionada con:

- Clientes.
- Operaciones de compra.
- Proveedores BNPL.
- Montos.
- Puntajes de crédito.
- Estados de pago.

---

# 🔐 Consideraciones de datos

El proyecto utiliza un dataset destinado a fines de práctica y desarrollo del portfolio.

No se utilizan credenciales, claves API ni información personal real para ejecutar el pipeline.

---

# 📚 Conceptos de Data Engineering aplicados

Este proyecto permite demostrar conocimientos prácticos en:

- ETL.
- Data Quality.
- Data Cleaning.
- Data Validation.
- Feature Engineering.
- Procesamiento de datos con Pandas.
- SQL.
- SQLite.
- Data Analytics.
- Testing.
- Docker.
- Arquitectura modular de pipelines.
- Logging.
- Generación de métricas de calidad.

---

# 🚀 Posibles mejoras futuras

Algunas mejoras que podrían incorporarse posteriormente:

- Incorporar un sistema de logging más estructurado.
- Separar configuración y parámetros del pipeline.
- Incorporar validaciones adicionales de calidad.
- Agregar más pruebas automatizadas.
- Incorporar un sistema de almacenamiento cloud.
- Implementar cargas incrementales.
- Incorporar un Data Warehouse.
- Crear un dashboard para visualizar las métricas generadas.
- Automatizar la ejecución mediante CI/CD.
- Incorporar orquestación del pipeline.

---

# 👨‍💻 Autor

Proyecto desarrollado como parte de mi portfolio de **Data Engineering**.

**JoseDiaz24-p / Portafolio-Data**
# Credit Card Fraud Data Pipeline

## Descripción

Pipeline ETL desarrollado para el procesamiento, validación,
almacenamiento y análisis descriptivo de transacciones de
tarjetas de crédito utilizando Python, Pandas, DuckDB
y Amazon S3.

El proyecto transforma datos transaccionales en información
estructurada y optimizada para consultas analíticas,
indicadores y reportería.

La arquitectura permite ejecutar el pipeline tanto en
entornos locales como en la nube y contenedores Docker.

## Objetivos

- Construir un pipeline ETL modular y reproducible.
- Implementar controles de calidad e integridad de datos.
- Generar variables para análisis transaccional.
- Almacenar información en formato Apache Parquet.
- Desarrollar consultas analíticas mediante SQL.
- Automatizar pruebas unitarias y de integración.
- Garantizar la portabilidad mediante Docker.

## Stack tecnológico

| Tecnología | Aplicación |
|---|---|
| Python 3.14 | Desarrollo y orquestación |
| Pandas | Transformación de datos |
| DuckDB | Extracción, almacenamiento y consultas SQL |
| Amazon S3 | Almacenamiento en la nube |
| Apache Parquet | Almacenamiento columnar |
| ZSTD | Compresión de datos |
| Docker | Contenerización |
| Pytest | Pruebas automatizadas |
| GitHub Actions | Integración continua |
| Logging | Registro y diagnóstico de ejecución |

## Dataset

El proyecto utiliza el dataset Credit Card Fraud Detection.

Fuente original:
https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud

El archivo CSV utilizado por el pipeline se encuentra
almacenado en Amazon S3.

### Características

| Indicador | Valor |
|---|---:|
| Registros originales | 284.807 |
| Columnas originales | 31 |
| Transacciones legítimas | 284.315 |
| Transacciones fraudulentas | 492 |
| Tasa de fraude | 0,1727% |
| Cobertura temporal aproximada | 48 horas |

Las variables V1 a V28 corresponden a características
anonimizadas del dataset.

La variable Time representa los segundos transcurridos
desde la primera transacción.

La variable Class identifica la clasificación registrada:

- 0: Transacción legítima.
- 1: Transacción fraudulenta.

## Arquitectura

```mermaid
flowchart TD
    A[Amazon S3 - CSV original] --> B[Extract - DuckDB]
    B --> C[Transform - Pandas]
    C --> D[Validación de esquema]
    D --> E[Diagnóstico de calidad]
    E --> F[Validación de integridad]
    F --> G[Enriquecimiento]
    G --> H[Load - DuckDB]
    H --> I[Parquet local]
    H --> J[Amazon S3 - Parquet]
    I --> K[Analytics - SQL]
    J --> K
    K --> L[KPIs y reportería]
    L -.-> M[Power BI - Planificado]
```

## Estructura del proyecto

```text
03-credit-card-fraud-pipeline/
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── analytics.py
├── tests/
│   └── test_pipeline.py
├── output/
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── run_pipeline.py
└── README.md
```

## Etapas del pipeline

### 1. Extracción

Archivo: `src/extract.py`

- Lectura remota de archivos CSV desde Amazon S3.
- Extracción mediante DuckDB.
- Conversión a Pandas DataFrame.
- Identificación de registros, columnas y tipos de datos.

### 2. Transformación

Archivo: `src/transform.py`

El proceso incorpora cuatro etapas:

1. Validación del esquema.
2. Diagnóstico de calidad.
3. Verificación de integridad.
4. Enriquecimiento de datos.

#### Controles de calidad

- Detección de valores nulos.
- Detección de valores infinitos.
- Validación de columnas obligatorias.
- Validación de tipos de datos.
- Identificación de montos negativos.
- Identificación de tiempos negativos.
- Validación de etiquetas de clasificación.
- Identificación de registros repetidos.

Los registros exactamente iguales se conservan debido
a la ausencia de un identificador único que permita
confirmar que representan transacciones duplicadas.

#### Variables generadas

| Variable | Descripción |
|---|---|
| elapsed_minutes | Minutos transcurridos |
| elapsed_hour | Hora relativa |
| elapsed_day | Día relativo |
| transaction_status | Clasificación descriptiva |
| is_zero_amount | Identificación de montos cero |
| is_exact_duplicate_group | Pertenencia a un grupo repetido |
| is_repeat_exact | Repetición exacta adicional |

### 3. Carga

Archivo: `src/load.py`

- Generación de archivos Apache Parquet.
- Compresión mediante ZSTD.
- Almacenamiento local o en Amazon S3.
- Validación de cantidad de registros almacenados.
- Verificación de la distribución de clases.

#### Destino local

```text
output/creditcard_clean.parquet
```

#### Destino en AWS S3

```text
credit-card-fraud-pipeline/
└── processed/
    └── creditcard_clean.parquet
```

El almacenamiento local es el modo predeterminado
y no requiere credenciales de AWS.

### 4. Análisis

Archivo: `src/analytics.py`

Se implementan seis consultas analíticas:

1. KPIs generales.
2. Resumen por clase de transacción.
3. Transacciones por día relativo.
4. Volumen de transacciones por hora relativa.
5. Indicadores de calidad de datos.
6. Impacto de los registros repetidos.

Las consultas se ejecutan directamente sobre los
archivos Parquet mediante DuckDB y SQL.

### 5. Orquestación

Archivo: `run_pipeline.py`

Coordina la ejecución completa del proceso.

Incluye:

- Logging estructurado.
- Medición de tiempos por etapa.
- Manejo centralizado de excepciones.
- Identificación de la etapa que genera un error.
- Configuración mediante variables de entorno.
- Códigos de salida para automatización.

## Resultados

### Procesamiento de datos

| Indicador | Resultado |
|---|---:|
| Registros extraídos | 284.807 |
| Registros transformados | 284.807 |
| Registros almacenados | 284.807 |
| Registros eliminados | 0 |
| Registros conservados | 100% |
| Columnas originales | 31 |
| Columnas finales | 38 |
| Variables generadas | 7 |
| Consultas analíticas | 6 |

### Calidad de datos

| Indicador | Resultado |
|---|---:|
| Valores nulos | 0 |
| Valores infinitos | 0 |
| Montos negativos | 0 |
| Tiempos negativos | 0 |
| Etiquetas inválidas | 0 |
| Registros con monto cero | 1.825 |
| Registros en grupos repetidos | 1.854 |
| Repeticiones adicionales | 1.081 |

### Indicadores analíticos

| Indicador | Resultado |
|---|---:|
| Total de transacciones | 284.807 |
| Transacciones legítimas | 284.315 |
| Transacciones fraudulentas | 492 |
| Tasa de fraude | 0,1727% |
| Monto total registrado | 25.162.590,01 |
| Monto de transacciones fraudulentas | 60.127,97 |
| Monto promedio | 88,35 |

Los montos se presentan en las unidades originales
del dataset, sin asumir una moneda específica.

El proyecto realiza análisis descriptivo sobre
etiquetas existentes y no implementa un modelo
predictivo de fraude.

## Instalación y ejecución local

Clonar el repositorio:

```bash
git clone https://github.com/JoseDiaz24-p/Portafolio-Data.git
```

Ingresar al proyecto:

```bash
cd Portafolio-Data/03-credit-card-fraud-pipeline
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

Ejecutar el pipeline:

```bash
python run_pipeline.py
```

Se requiere conexión a Internet para acceder al
dataset original y a las extensiones de DuckDB
que sean necesarias.

## Ejecución en AWS S3

El modo S3 requiere credenciales de AWS configuradas
y permisos sobre los recursos correspondientes.

### Windows CMD

```cmd
set LOAD_MODE=s3
python run_pipeline.py
```

### Linux

```bash
LOAD_MODE=s3 python run_pipeline.py
```

## Docker

Construir la imagen:

```bash
docker build -t credit-card-fraud-pipeline:1.0 .
```

### Ejecutar en Windows CMD

```cmd
docker run --rm -e LOAD_MODE=local -v "%cd%/output:/app/output" credit-card-fraud-pipeline:1.0
```

### Ejecutar en Linux

```bash
docker run --rm -e LOAD_MODE=local -v "$(pwd)/output:/app/output" credit-card-fraud-pipeline:1.0
```

El volumen permite conservar el archivo Parquet
generado después de finalizar el contenedor.

## Pruebas automatizadas

El proyecto cuenta con 15 casos de prueba que
validan diferentes componentes del pipeline.

- Validación del esquema.
- Detección de columnas faltantes.
- Detección de datasets vacíos.
- Validación de tipos de datos.
- Detección de valores inválidos.
- Generación de variables temporales.
- Clasificación descriptiva de transacciones.
- Conservación de montos cero.
- Identificación de registros repetidos.
- Conservación del DataFrame original.
- Integración de transformación, carga y análisis.

Ejecutar las pruebas localmente:

```bash
python -m pytest -v
```

Ejecutar las pruebas dentro de Docker:

```bash
docker run --rm credit-card-fraud-pipeline:1.0 python -m pytest -v
```

### Resultados verificados

| Entorno | Pruebas exitosas | Tiempo |
|---|---:|---:|
| Windows | 15/15 | 1,53 s |
| Docker/Linux | 15/15 | 1,22 s |

Las pruebas utilizan datos sintéticos y directorios
temporales, sin necesidad de acceder a Amazon S3.

## Integración continua

GitHub Actions está configurado para ejecutar
automáticamente las pruebas en:

- Ubuntu Linux.
- Windows.
- Python 3.14.

Los eventos configurados incluyen:

- Push a la rama main.
- Pull requests hacia main.
- Ejecución manual.

## Rendimiento observado

| Etapa | Windows local | AWS S3 | Docker local |
|---|---:|---:|---:|
| Extracción | 111,87 s | 209,09 s | 49,69 s |
| Transformación | 7,12 s | 7,24 s | 4,68 s |
| Carga | 0,58 s | 387,58 s | 0,99 s |
| Análisis | 0,14 s | 9,78 s | 0,23 s |
| Total | 119,73 s | 613,69 s | 55,59 s |

Los tiempos corresponden a ejecuciones individuales.
Pueden variar según las condiciones de red, hardware
y entorno de ejecución.

## Próximas mejoras

- [ ] Integración con Power BI.
- [ ] Orquestación mediante Apache Airflow.
- [ ] Automatización de ejecuciones programadas.
- [ ] Monitoreo centralizado del pipeline.
- [ ] Optimización de las operaciones de entrada y salida.

## Autor

José Díaz Orellana

Analista Programador — INACAP.

Proyecto personal orientado a Data Engineering
y Data Analytics.
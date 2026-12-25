# BNPL Data Pipeline

## Descripción

Pipeline ETL orientado al procesamiento, transformación,
validación y análisis descriptivo de operaciones BNPL
(Buy Now, Pay Later).

El proyecto permite transformar datos transaccionales
en información estructurada para la generación de
indicadores, reportes y análisis de calidad de datos,
utilizando Python, Pandas, DuckDB y Amazon S3.

## Objetivos

- Desarrollar un pipeline ETL modular y reproducible.
- Implementar controles de calidad e integridad.
- Identificar registros duplicados e inconsistencias.
- Seleccionar información relevante para el análisis.
- Almacenar datos procesados en formato Apache Parquet.
- Generar indicadores analíticos mediante SQL.
- Implementar pruebas unitarias y de integración.

## Stack tecnológico

| Tecnología | Aplicación |
|---|---|
| Python 3.14 | Desarrollo y orquestación |
| Pandas | Transformación de datos |
| NumPy | Detección de valores infinitos |
| DuckDB | Extracción, almacenamiento y análisis SQL |
| Amazon S3 | Almacenamiento en la nube |
| Apache Parquet | Almacenamiento columnar |
| ZSTD | Compresión de datos |
| Pytest | Pruebas automatizadas |
| Logging | Registro de ejecución |

## Dataset

El proyecto utiliza el archivo `bnpl_dataset_v2.csv`,
almacenado en Amazon S3.

### Características

| Indicador | Valor |
|---|---:|
| Registros originales | 50.000 |
| Columnas originales | 13 |
| Columnas seleccionadas | 9 |
| Columnas finales | 11 |
| Variables generadas | 2 |

El alcance del proyecto es exclusivamente descriptivo.
No implementa modelos predictivos, decisiones de
elegibilidad ni sistemas de concesión de crédito.

## Estructura del proyecto


02-bnpl-data-pipeline/
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── analytics.py
├── tests/
│   └── test_pipeline.py
├── output/
├── requirements.txt
├── run_pipeline.py
└── README.md


## Instalación y ejecución local

Clonar el repositorio:

```bash
git clone https://github.com/JoseDiaz24-p/Portafolio-Data.git
```

Ingresar al proyecto:

```bash
cd Portafolio-Data/02-bnpl-data-pipeline
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

Ejecutar el pipeline:

```bash
python run_pipeline.py
```

El modo local no requiere credenciales de AWS para
la lectura del archivo público de origen.

Se requiere conexión a Internet para acceder al
dataset remoto y a las extensiones necesarias
de DuckDB.


## Autor

José Díaz Orellana

Analista Programador — INACAP.

Proyecto personal orientado a Data Engineering
y Data Analytics.
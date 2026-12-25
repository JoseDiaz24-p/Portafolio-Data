import os

import pandas as pd

from src.load import (
    conectar_duckdb,
    determinar_destino
)

def kpis_generales(conexion, ruta: str) -> pd.DataFrame:
    """
    01  KPIs generales: Total de operaciones,
    monto total y promedio
    """
    consulta = """
        SELECT
            COUNT(*) AS total_operaciones,
            ROUND(SUM(Purchase_Amount), 2) AS monto_total,
            ROUND(AVG(Purchase_Amount), 2) AS monto_promedio
        FROM read_parquet(?)
    """
    return conexion.execute(consulta, [ruta]).df()


def estados(conexion, ruta: str) -> pd.DataFrame:
    """
    02  Estados de pago: Cantidad y porcentaje por estado
    """
    consulta = """
        SELECT 
            estado_pago, 
            COUNT(*) AS cantidad,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) AS porcentaje_estado
        FROM read_parquet(?)
        GROUP BY estado_pago
        ORDER BY cantidad DESC
    """
    return conexion.execute(consulta, [ruta]).df()


def proveedores(conexion, ruta: str) -> pd.DataFrame:
    """
    03  Proveedores: Cantidad de operaciones
    y montos registrados
    """
    consulta = """
        SELECT 
            BNPL_Provider AS proveedor,
            COUNT(*) AS cantidad_operaciones,
            ROUND(SUM(Purchase_Amount), 2) AS monto_total,
            ROUND(AVG(Purchase_Amount), 2) AS monto_promedio
        FROM read_parquet(?)
        GROUP BY BNPL_Provider
        ORDER BY cantidad_operaciones DESC
    """
    return conexion.execute(consulta, [ruta]).df()


def categoria_compra(conexion, ruta: str) -> pd.DataFrame:
    """
    04  Categorías de compra:
        Cantidad de operaciones y monto promedio
    """
    consulta = """
        SELECT 
            Purchase_Category AS categoria,
            COUNT(*) AS cantidad_operaciones,
            ROUND(SUM(Purchase_Amount), 2) AS monto_total,
            ROUND(AVG(Purchase_Amount), 2) AS monto_promedio
        FROM read_parquet(?)
        GROUP BY Purchase_Category
        ORDER BY cantidad_operaciones DESC
    """
    return conexion.execute(consulta, [ruta]).df()


def estadisticas_montos(conexion, ruta: str) -> pd.DataFrame:
    """
    05  Estadísticas de montos: Mínimo, máximo, promedio y mediana
    """
    consulta = """
        SELECT 
            ROUND(MIN(Purchase_Amount), 2) AS monto_minimo,
            ROUND(MAX(Purchase_Amount), 2) AS monto_maximo,
            ROUND(AVG(Purchase_Amount), 2) AS monto_promedio,
            ROUND(MEDIAN(Purchase_Amount), 2) AS monto_mediana
        FROM read_parquet(?)
    """
    return conexion.execute(consulta, [ruta]).df()


def calidad_datos(conexion, ruta: str) -> pd.DataFrame:
    """
    06  Calidad de datos: Nulos, identificadores reales repetidos y estados inválidos
  
    """
    consulta = """
        SELECT 
            COUNT(*) AS total_registros,
            COUNT(*) FILTER (
                WHERE Transaction_ID IS NULL OR Transaction_ID = 'SIN_ID'
            ) AS ids_desconocidos,
            COUNT(Transaction_ID) FILTER (
                WHERE Transaction_ID IS NOT NULL AND Transaction_ID <> 'SIN_ID'
            ) - COUNT(DISTINCT Transaction_ID) FILTER (
                WHERE Transaction_ID IS NOT NULL AND Transaction_ID <> 'SIN_ID'
            ) AS identificadores_repetidos_reales,
            COUNT(*) - COUNT(Customer_Age) AS edades_nulas,
            COUNT(*) - COUNT(Purchase_Amount) AS montos_nulos,
            COUNT(*) - COUNT(Repayment_Status) AS estados_nulos,
            COUNT(*) FILTER (
                WHERE Repayment_Status IS NOT NULL
                  AND Repayment_Status NOT IN ('Paid On Time', 'Late Payment', 'Defaulted')
            ) AS estados_invalidos
        FROM read_parquet(?)
    """
    return conexion.execute(consulta, [ruta]).df()


def analizar_datos(ruta: str):
    """
    Coordina todas las consultas analíticas.

    Detecta automáticamente si el archivo
    está almacenado localmente o en Amazon S3.
    """

    print("\n========== ANÁLISIS DE DATOS ==========")

    # Identificar el tipo de almacenamiento.
    modo = "s3" if ruta.startswith("s3://") else "local"

    print(f"Origen de datos: {ruta}")

    print(f"Modo de lectura: {modo}")

    # Reutilizar la conexión desarrollada en load.py.
    conexion = conectar_duckdb(modo)

    try:

        resultados = {

            "KPIs generales":
                kpis_generales(conexion, ruta),

            "Estados de pago":
                estados(conexion, ruta),

            "Proveedores":
                proveedores(conexion, ruta),

            "Categorias de compra":
                categoria_compra(conexion, ruta),

            "Estadisticas de Montos":
                estadisticas_montos(conexion, ruta),

            "Calidad de datos":
                calidad_datos(conexion, ruta)

        }

        # Mostrar los resultados de cada consulta.
        for nombre, resultado in resultados.items():

            print(f"\n========== {nombre.upper()} ==========")

            print(resultado.to_string(index=False))

        # Devolver los resultados para utilizarlos
        # posteriormente en reportes o pruebas.
        return resultados

    finally:

        # Cerrar la conexión.
        conexion.close()
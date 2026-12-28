import os

import pandas as pd

from src.load import (
    conectar_duckdb,
    determinar_destino
)


def kpis_generales(conexion, ruta: str) -> pd.DataFrame:
    """
    Calcula los principales indicadores
    del dataset procesado.
    """

    consulta = """
        SELECT
            COUNT(*) AS total_registros,

            ROUND(
                SUM(monto_total), 2
            ) AS monto_total_registrado_usd,

            ROUND(
                AVG(monto_total), 2
            ) AS monto_promedio_usd,

            ROUND(
                SUM(distancia_viaje) FILTER (
                    WHERE duracion_distancia_valida
                ), 2
            ) AS distancia_total_millas,

            ROUND(
                AVG(distancia_viaje) FILTER (
                    WHERE duracion_distancia_valida
                ), 2
            ) AS distancia_promedio_millas,

            ROUND(
                AVG(duracion_viaje_minutos) FILTER (
                    WHERE duracion_distancia_valida
                ), 2
            ) AS duracion_promedio_minutos,

            COUNT(*) FILTER (
                WHERE duracion_distancia_valida
            ) AS registros_aptos_duracion_distancia

        FROM read_parquet(?)
    """

    return conexion.execute(
        consulta,
        [ruta]
    ).df()


def viajes_por_proveedor(
    conexion,
    ruta: str
) -> pd.DataFrame:
    """
    Analiza la actividad registrada
    por cada proveedor de taxis.
    """

    consulta = """
        SELECT
            id_proveedor AS proveedor,

            COUNT(*) AS cantidad_registros,

            ROUND(
                SUM(monto_total), 2
            ) AS monto_total_usd,

            ROUND(
                AVG(monto_total), 2
            ) AS monto_promedio_usd

        FROM read_parquet(?)

        GROUP BY id_proveedor

        ORDER BY cantidad_registros DESC
    """

    return conexion.execute(
        consulta,
        [ruta]
    ).df()


def analisis_metodos_pago(
    conexion,
    ruta: str
) -> pd.DataFrame:
    """
    Analiza la distribución de los métodos
    y estados de pago registrados.
    """

    consulta = """
        SELECT
            tipo_pago AS codigo_pago,

            CASE tipo_pago

                WHEN 0 THEN 'Flex Fare'

                WHEN 1 THEN 'Tarjeta de crédito'

                WHEN 2 THEN 'Efectivo'

                WHEN 3 THEN 'Sin cobro'

                WHEN 4 THEN 'Disputa'

                WHEN 5 THEN 'Desconocido'

                WHEN 6 THEN 'Anulado'

                ELSE 'Otro'

            END AS metodo_pago,

            COUNT(*) AS cantidad_registros,

            ROUND(
                SUM(monto_total), 2
            ) AS monto_total_usd

        FROM read_parquet(?)

        GROUP BY tipo_pago

        ORDER BY cantidad_registros DESC
    """

    return conexion.execute(
        consulta,
        [ruta]
    ).df()


def viajes_por_hora(
    conexion,
    ruta: str
) -> pd.DataFrame:
    """
    Identifica las horas con mayor
    cantidad de registros de viajes.
    """

    consulta = """
        SELECT
            hora_inicio AS hora,

            COUNT(*) AS cantidad_registros,

            ROUND(
                AVG(duracion_viaje_minutos) FILTER (
                    WHERE duracion_distancia_valida
                ), 2
            ) AS duracion_promedio_minutos,

            ROUND(
                SUM(monto_total), 2
            ) AS monto_total_usd

        FROM read_parquet(?)

        GROUP BY hora_inicio

        ORDER BY hora_inicio
    """

    return conexion.execute(
        consulta,
        [ruta]
    ).df()


def viajes_por_dia(
    conexion,
    ruta: str
) -> pd.DataFrame:
    """
    Analiza la actividad diaria registrada
    en el archivo procesado.
    """

    consulta = """
        SELECT
            CAST(fecha_inicio AS DATE) AS fecha,

            COUNT(*) AS cantidad_registros,

            ROUND(
                SUM(monto_total), 2
            ) AS monto_total_usd,

            ROUND(
                AVG(distancia_viaje) FILTER (
                    WHERE duracion_distancia_valida
                ), 2
            ) AS distancia_promedio_millas

        FROM read_parquet(?)

        GROUP BY fecha_inicio

        ORDER BY fecha_inicio
    """

    return conexion.execute(
        consulta,
        [ruta]
    ).df()


def analizar_calidad(
    conexion,
    ruta: str
) -> pd.DataFrame:
    """
    Consulta las anomalías utilizando
    los indicadores creados en transform.py.
    """

    consulta = """
        SELECT
            COUNT(*) AS registros_totales,

            COUNT(*) FILTER (
                WHERE es_duracion_cero
            ) AS duracion_cero,

            COUNT(*) FILTER (
                WHERE es_distancia_cero
            ) AS distancia_cero,

            COUNT(*) FILTER (
                WHERE tiene_monto_negativo
            ) AS montos_negativos,

            COUNT(*) FILTER (
                WHERE es_pasajero_desconocido
            ) AS pasajeros_desconocidos,

            COUNT(*) FILTER (
                WHERE es_cero_pasajeros
            ) AS pasajeros_cero,

            COUNT(*) FILTER (
                WHERE NOT duracion_distancia_valida
            ) AS registros_no_aptos_duracion_distancia

        FROM read_parquet(?)
    """

    return conexion.execute(
        consulta,
        [ruta]
    ).df()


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

            "Viajes por proveedor":
                viajes_por_proveedor(conexion, ruta),

            "Métodos de pago":
                analisis_metodos_pago(conexion, ruta),

            "Viajes por hora":
                viajes_por_hora(conexion, ruta),

            "Viajes por día":
                viajes_por_dia(conexion, ruta),

            "Calidad de datos":
                analizar_calidad(conexion, ruta)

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

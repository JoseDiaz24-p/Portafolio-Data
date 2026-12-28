import os

import pandas as pd

from src.load import conectar_duckdb, determinar_destino


# ==========================================
# CONSULTAS ANALÍTICAS
# ==========================================


def kpis_generales(conexion, origen) -> pd.DataFrame:
    """
    Calcula los principales indicadores del dataset.
    """

    consulta = """
        SELECT
            COUNT(*) AS total_transacciones,

            COUNT(*) FILTER (
                WHERE clase_fraude = 0
            ) AS transacciones_legitimas,

            COUNT(*) FILTER (
                WHERE clase_fraude = 1
            ) AS transacciones_fraudulentas,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE clase_fraude = 1
                ) / NULLIF(COUNT(*), 0),
                4
            ) AS tasa_fraude_pct,

            ROUND(
                SUM(monto), 2
            ) AS monto_total,

            ROUND(
                SUM(monto) FILTER (
                    WHERE clase_fraude = 1
                ), 2
            ) AS monto_transacciones_fraudulentas,

            ROUND(
                AVG(monto), 2
            ) AS monto_promedio

        FROM read_parquet(?)
    """

    return conexion.execute(
        consulta,
        [origen]
    ).df()


def resumen_por_clase(conexion, origen) -> pd.DataFrame:
    """
    Compara las estadísticas descriptivas
    de las transacciones legítimas y fraudulentas.
    """

    consulta = """
        SELECT
            clase_fraude AS clase,

            estado_transaccion AS tipo_transaccion,

            COUNT(*) AS cantidad_transacciones,

            ROUND(
                SUM(monto), 2
            ) AS monto_total,

            ROUND(
                AVG(monto), 2
            ) AS monto_promedio,

            ROUND(
                MEDIAN(monto), 2
            ) AS monto_mediano,

            ROUND(
                MIN(monto), 2
            ) AS monto_minimo,

            ROUND(
                MAX(monto), 2
            ) AS monto_maximo

        FROM read_parquet(?)

        GROUP BY
            clase_fraude,
            estado_transaccion

        ORDER BY clase
    """

    return conexion.execute(
        consulta,
        [origen]
    ).df()


def transacciones_por_dia(conexion, origen) -> pd.DataFrame:
    """
    Analiza las transacciones por día relativo
    desde el comienzo del dataset.

    No representa fechas reales del calendario.
    """

    consulta = """
        SELECT
            dia_transcurrido AS dia_relativo,

            COUNT(*) AS total_transacciones,

            COUNT(*) FILTER (
                WHERE clase_fraude = 0
            ) AS transacciones_legitimas,

            COUNT(*) FILTER (
                WHERE clase_fraude = 1
            ) AS transacciones_fraudulentas,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE clase_fraude = 1
                ) / NULLIF(COUNT(*), 0),
                4
            ) AS tasa_fraude_pct,

            ROUND(
                SUM(monto), 2
            ) AS monto_total

        FROM read_parquet(?)

        GROUP BY dia_transcurrido

        ORDER BY dia_transcurrido
    """

    return conexion.execute(
        consulta,
        [origen]
    ).df()


def transacciones_por_hora(conexion, origen) -> pd.DataFrame:
    """
    Analiza el volumen de transacciones
    durante las 48 horas del dataset.

    Las horas son relativas al primer registro,
    no corresponden a horas reales del día.
    """

    consulta = """
        SELECT
            hora_transcurrida AS hora_relativa,

            COUNT(*) AS total_transacciones,

            ROUND(
                SUM(monto), 2
            ) AS monto_total,

            ROUND(
                AVG(monto), 2
            ) AS monto_promedio

        FROM read_parquet(?)

        GROUP BY hora_transcurrida

        ORDER BY hora_transcurrida
    """

    return conexion.execute(
        consulta,
        [origen]
    ).df()


def calidad_datos(conexion, origen) -> pd.DataFrame:
    """
    Genera indicadores de calidad de los
    registros almacenados en el archivo Parquet.
    """

    consulta = """
        SELECT
            COUNT(*) AS registros_totales,

            COUNT(*) FILTER (
                WHERE es_monto_cero
            ) AS montos_cero,

            COUNT(*) FILTER (
                WHERE es_grupo_duplicado_exacto
            ) AS registros_en_grupos_duplicados,

            COUNT(*) FILTER (
                WHERE es_repeticion_exacta
            ) AS repeticiones_adicionales,

            COUNT(*) FILTER (
                WHERE monto < 0
            ) AS montos_negativos,

            COUNT(*) FILTER (
                WHERE tiempo_segundos < 0
            ) AS tiempos_negativos,

            COUNT(*) FILTER (
                WHERE clase_fraude IS NULL
                OR clase_fraude NOT IN (0, 1)
            ) AS etiquetas_invalidas

        FROM read_parquet(?)
    """

    return conexion.execute(
        consulta,
        [origen]
    ).df()


def impacto_registros_repetidos(
    conexion,
    origen
) -> pd.DataFrame:
    """
    Compara las métricas utilizando dos escenarios:

    1. Todos los registros originales.
    2. Excluyendo las repeticiones exactas adicionales.

    No modifica ni elimina físicamente los registros.
    """

    consulta = """
        WITH datos AS (
            SELECT
                clase_fraude,
                monto,
                es_repeticion_exacta

            FROM read_parquet(?)
        )

        SELECT
            'Dataset completo' AS escenario,

            COUNT(*) AS total_transacciones,

            COUNT(*) FILTER (
                WHERE clase_fraude = 1
            ) AS transacciones_fraudulentas,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE clase_fraude = 1
                ) / NULLIF(COUNT(*), 0),
                4
            ) AS tasa_fraude_pct,

            ROUND(
                SUM(monto), 2
            ) AS monto_total

        FROM datos

        UNION ALL

        SELECT
            'Sin repeticiones adicionales' AS escenario,

            COUNT(*) AS total_transacciones,

            COUNT(*) FILTER (
                WHERE clase_fraude = 1
            ) AS transacciones_fraudulentas,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE clase_fraude = 1
                ) / NULLIF(COUNT(*), 0),
                4
            ) AS tasa_fraude_pct,

            ROUND(
                SUM(monto), 2
            ) AS monto_total

        FROM datos

        WHERE NOT es_repeticion_exacta
    """

    return conexion.execute(
        consulta,
        [origen]
    ).df()


# ==========================================
# FUNCIÓN PRINCIPAL DE ANÁLISIS
# ==========================================


def analizar_datos(
    origen: str | None = None
) -> dict[str, pd.DataFrame]:
    """
    Ejecuta todas las consultas analíticas.

    Permite consultar archivos Parquet locales
    o almacenados en Amazon S3.

    Retorna un diccionario con los DataFrames
    resultantes de cada consulta.
    """

    # Si no se proporciona un origen, se utiliza
    # el modo de almacenamiento configurado.
    if origen is None:

        modo = os.getenv(
            "LOAD_MODE",
            "local"
        ).strip().lower()

        origen = str(determinar_destino(modo))

    else:

        origen = str(origen)

        # Detectar automáticamente el almacenamiento.
        modo = (
            "s3"
            if origen.startswith("s3://")
            else "local"
        )

    print("\n========== ANÁLISIS DE DATOS ==========")
    print(f"Origen de datos: {origen}")
    print(f"Modo de lectura: {modo}")

    conexion = conectar_duckdb(modo)

    try:

        # Ejecutar las seis consultas analíticas.
        resultados = {
            "kpis_generales": kpis_generales(
                conexion, origen
            ),

            "resumen_por_clase": resumen_por_clase(
                conexion, origen
            ),

            "transacciones_por_dia": transacciones_por_dia(
                conexion, origen
            ),

            "transacciones_por_hora": transacciones_por_hora(
                conexion, origen
            ),

            "calidad_datos": calidad_datos(
                conexion, origen
            ),

            "impacto_registros_repetidos": impacto_registros_repetidos(
                conexion, origen
            )
        }

        # Mostrar cada resultado en la terminal.
        for nombre, dataframe in resultados.items():

            titulo = nombre.replace("_", " ").upper()

            print(f"\n========== {titulo} ==========")

            print(
                dataframe.to_string(index=False)
            )

        return resultados

    finally:

        # Liberar los recursos de DuckDB,
        # incluso si ocurre una excepción.
        conexion.close()

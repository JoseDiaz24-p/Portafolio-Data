import os
from pathlib import Path

import duckdb
import pandas as pd


# Obtener la ruta raíz del proyecto.
BASE_DIR = Path(__file__).resolve().parent.parent


# Destino de almacenamiento local.
LOCAL_OUTPUT = (
    BASE_DIR
    / "output"
    / "bnpl_clean.parquet"
)


# Destino de almacenamiento en Amazon S3.
S3_OUTPUT = (
    "s3://portfolio-data-engineering-jose-2026/"
    "bnpl-data-pipeline/"
    "processed/"
    "bnpl_clean.parquet"
)


def conectar_duckdb(modo: str):
    """
    Crea una conexión con DuckDB en memoria.

    Configura las extensiones de AWS
    únicamente cuando se utiliza el modo S3.
    """

    conexion = duckdb.connect(database=":memory:")

    try:

        if modo == "s3":

            # Habilitar el almacenamiento remoto.
            conexion.execute("INSTALL httpfs;")
            conexion.execute("LOAD httpfs;")

            # Habilitar las credenciales de AWS.
            conexion.execute("INSTALL aws;")
            conexion.execute("LOAD aws;")

            # Recuperar las credenciales configuradas
            # sin almacenarlas directamente en el código.
            conexion.execute("""
                CREATE SECRET aws_s3 (
                    TYPE s3,
                    PROVIDER credential_chain,
                    REGION 'us-east-2'
                );
            """)

        return conexion

    except Exception:

        conexion.close()

        raise


def determinar_destino(modo: str) -> str:
    """
    Selecciona el destino del archivo procesado.
    """

    if modo == "local":

        # Crear la carpeta output automáticamente.
        LOCAL_OUTPUT.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        return LOCAL_OUTPUT.as_posix()

    elif modo == "s3":

        return S3_OUTPUT

    else:

        raise ValueError(
            "LOAD_MODE debe ser 'local' o 's3'."
        )


def validar_carga(
    conexion,
    df: pd.DataFrame,
    destino: str
):
    """
    Verifica que los registros, montos y
    estados de pago se conserven después de la carga.
    """

    print("\n========== VALIDACIÓN DE CARGA ==========")

    # Obtener las métricas esperadas desde el DataFrame.
    registros_esperados = len(df)
    monto_total_esperado = float(df["monto_compra"].sum())
    pagos_al_dia_esperados = (df["estado_pago"] == "Al Día").sum()
    pagos_tardios_esperados = (df["estado_pago"] == "Pago Tardío").sum()
    incumplimientos_esperados = (df["estado_pago"] == "Incumplimiento").sum()

    # Consultar directamente el archivo Parquet generado.
    consulta = """
        SELECT
            COUNT(*) AS total_registros,
            COALESCE(SUM(monto_compra), 0.0) AS monto_total,
            COUNT(*) FILTER (
                WHERE estado_pago = 'Al Día'
            ) AS pagos_al_dia,
            COUNT(*) FILTER (
                WHERE estado_pago = 'Pago Tardío'
            ) AS pagos_tardios,
            COUNT(*) FILTER (
                WHERE estado_pago = 'Incumplimiento'
            ) AS incumplimientos
        FROM read_parquet(?)
    """

    resultado = conexion.execute(
        consulta,
        [destino]
    ).fetchone()

    registros_cargados = resultado[0]
    monto_total_cargado = float(resultado[1])
    pagos_al_dia_cargados = resultado[2]
    pagos_tardios_cargados = resultado[3]
    incumplimientos_cargados = resultado[4]

    # Validar la cantidad total de registros.
    if registros_cargados != registros_esperados:
        raise ValueError(
            "La cantidad de registros cargados no coincide."
        )

    # Validar que el monto total acumulado no haya variado.
    if abs(monto_total_cargado - monto_total_esperado) > 0.01:
        raise ValueError(
            "El monto total de compras cambió tras la carga."
        )

    # Validar la distribución de estados de pago.
    if (
        pagos_al_dia_cargados != pagos_al_dia_esperados
        or pagos_tardios_cargados != pagos_tardios_esperados
        or incumplimientos_cargados != incumplimientos_esperados
    ):
        raise ValueError(
            "La distribución de estados de pago cambió tras la carga."
        )

    print(f"Registros almacenados: {registros_cargados:,}")
    print(f"Monto total almacenado: {monto_total_cargado:,.2f}")
    print(f"Pagos al día: {pagos_al_dia_cargados:,}")
    print(f"Pagos tardíos: {pagos_tardios_cargados:,}")
    print(f"Incumplimientos: {incumplimientos_cargados:,}")
    print("Validación de carga exitosa.")


def cargar_datos(df: pd.DataFrame) -> str:
    """
    Almacena las transacciones BNPL procesadas
    en formato Parquet con compresión ZSTD.

    Devuelve la ruta del archivo generado.
    """

    print("\n========== CARGA DE DATOS ==========")

    # Evitar la carga de un dataset vacío.
    if df.empty:

        raise ValueError(
            "No se puede almacenar un dataset vacío."
        )

    # Obtener la modalidad de almacenamiento.
    modo = os.getenv(
        "LOAD_MODE",
        "local"
    ).strip().lower()

    print(f"Modo de almacenamiento: {modo}")

    # Determinar la ruta de destino.
    destino = determinar_destino(modo)

    # Establecer la conexión.
    conexion = conectar_duckdb(modo)

    try:

        # Registrar el DataFrame como una
        # relación temporal de DuckDB.
        conexion.register(
            "transacciones_bnpl",
            df
        )

        # Escapar comillas para utilizar la ruta en SQL.
        destino_sql = destino.replace("'", "''")

        # Exportar las transacciones a Parquet.
        conexion.execute(f"""
            COPY transacciones_bnpl
            TO '{destino_sql}'
            (
                FORMAT PARQUET,
                COMPRESSION ZSTD
            );
        """)

        # Verificar los registros y métricas
        # después de generar el archivo.
        validar_carga(
            conexion,
            df,
            destino
        )

        print("\nCarga finalizada correctamente.")

        print(f"Destino: {destino}")

        return destino

    finally:

        conexion.close()

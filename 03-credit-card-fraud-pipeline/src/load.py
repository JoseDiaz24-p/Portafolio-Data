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
    / "creditcard_clean.parquet"
)


# Destino de almacenamiento en Amazon S3.
S3_OUTPUT = (
    "s3://portfolio-data-engineering-jose-2026/"
    "credit-card-fraud-pipeline/"
    "processed/"
    "creditcard_clean.parquet"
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
    Verifica que los registros y la distribución
    de clases se conserven después de la carga.
    """

    print("\n========== VALIDACIÓN DE CARGA ==========")

    # Obtener las cantidades esperadas
    # desde el DataFrame transformado.
    registros_esperados = len(df)

    legitimas_esperadas = (df["clase_fraude"] == 0).sum()

    fraudulentas_esperadas = (df["clase_fraude"] == 1).sum()

    # Consultar directamente el archivo generado.
    consulta = """
        SELECT
            COUNT(*) AS total_registros,

            COUNT(*) FILTER (
                WHERE clase_fraude = 0
            ) AS transacciones_legitimas,

            COUNT(*) FILTER (
                WHERE clase_fraude = 1
            ) AS transacciones_fraudulentas

        FROM read_parquet(?)
    """

    resultado = conexion.execute(
        consulta,
        [destino]
    ).fetchone()

    registros_cargados = resultado[0]

    legitimas_cargadas = resultado[1]

    fraudulentas_cargadas = resultado[2]

    # Validar la cantidad total de registros.
    if registros_cargados != registros_esperados:

        raise ValueError(
            "La cantidad de registros cargados no coincide."
        )

    # Validar las transacciones legítimas.
    if legitimas_cargadas != legitimas_esperadas:

        raise ValueError(
            "La cantidad de transacciones legítimas cambió."
        )

    # Validar las transacciones fraudulentas.
    if fraudulentas_cargadas != fraudulentas_esperadas:

        raise ValueError(
            "La cantidad de transacciones fraudulentas cambió."
        )

    print(f"Registros almacenados: {registros_cargados:,}")

    print(f"Transacciones legítimas: {legitimas_cargadas:,}")

    print(f"Transacciones fraudulentas: {fraudulentas_cargadas:,}")

    print("Validación de carga exitosa.")


def cargar_datos(df: pd.DataFrame) -> str:
    """
    Almacena las transacciones procesadas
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
            "transacciones_limpias",
            df
        )

        # Escapar comillas para utilizar la ruta en SQL.
        destino_sql = destino.replace("'", "''")

        # Exportar las transacciones a Parquet.
        conexion.execute(f"""
            COPY transacciones_limpias
            TO '{destino_sql}'
            (
                FORMAT PARQUET,
                COMPRESSION ZSTD
            );
        """)

        # Verificar los registros y etiquetas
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

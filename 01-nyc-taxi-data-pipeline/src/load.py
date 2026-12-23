import os
from pathlib import Path

import duckdb
import pandas as pd


# Obtener la ruta raíz del proyecto,
# independientemente de dónde se ejecute el programa.
BASE_DIR = Path(__file__).resolve().parent.parent


# Ruta de almacenamiento local.
LOCAL_OUTPUT = (
    BASE_DIR
    / "output"
    / "yellow_tripdata_2026-01-clean.parquet"
)


# Ruta de almacenamiento en Amazon S3.
S3_OUTPUT = (
    "s3://portfolio-data-engineering-jose-2026/"
    "nyc-taxi-data-pipeline/"
    "processed/"
    "yellow_tripdata_2026-01-clean.parquet"
)


def conectar_duckdb(modo: str):
    """
    Crea una conexión con DuckDB.

    Si el modo es S3, habilita el acceso
    a AWS mediante las credenciales configuradas.
    """

    conexion = duckdb.connect(database=":memory:")

    try:

        if modo == "s3":

            # Habilitar acceso a almacenamiento remoto.
            conexion.execute("INSTALL httpfs;")
            conexion.execute("LOAD httpfs;")

            # Habilitar la extensión de AWS.
            conexion.execute("INSTALL aws;")
            conexion.execute("LOAD aws;")

            # Recuperar las credenciales AWS configuradas
            # en el entorno sin escribirlas en el código.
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
    Determina dónde se almacenará el archivo Parquet.
    """

    if modo == "local":

        # Crear la carpeta output si no existe.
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


def cargar_datos(df: pd.DataFrame) -> str:
    """
    Almacena los datos procesados en formato Parquet.

    Por defecto utiliza almacenamiento local.
    Opcionalmente permite almacenarlos en Amazon S3.

    Devuelve la ruta del archivo generado.
    """

    print("\n========== CARGA DE DATOS ==========")

    # Evitar almacenar un dataset vacío.
    if df.empty:

        raise ValueError(
            "No se puede cargar un DataFrame vacío."
        )

    # Obtener el modo de carga.
    # Si no existe la variable, utilizar local.
    modo = os.getenv(
        "LOAD_MODE",
        "local"
    ).strip().lower()

    print(f"Modo de almacenamiento: {modo}")

    # Obtener la ruta de destino.
    destino = determinar_destino(modo)

    # Crear la conexión según el modo seleccionado.
    conexion = conectar_duckdb(modo)

    try:

        # Registrar el DataFrame como una relación
        # temporal dentro de DuckDB.
        conexion.register("datos_limpios", df)

        # Preparar la ruta para su uso en SQL.
        destino_sql = destino.replace("'", "''")

        # Exportar los datos a formato Parquet
        # utilizando compresión ZSTD.
        conexion.execute(f"""
            COPY datos_limpios
            TO '{destino_sql}'
            (
                FORMAT PARQUET,
                COMPRESSION ZSTD
            );
        """)

        # Verificar que el archivo pueda leerse
        # y contenga la cantidad esperada de registros.
        registros_cargados = conexion.execute("""
            SELECT COUNT(*)
            FROM read_parquet(?)
        """, [destino]).fetchone()[0]

        # Comprobar la integridad de la carga.
        if registros_cargados != len(df):

            raise ValueError(
                "La cantidad de registros almacenados "
                "no coincide con los registros originales."
            )

        print("Carga finalizada correctamente.")

        print(f"Registros cargados: {registros_cargados:,}")

        print(f"Destino: {destino}")

        return destino

    finally:

        # Cerrar la conexión incluso si ocurre un error.
        conexion.close()

import duckdb
import pandas as pd


# URL del archivo Parquet almacenado en Amazon S3.
S3_URL = (
    "https://portfolio-data-engineering-jose-2026"
    ".s3.us-east-2.amazonaws.com/"
    "nyc-taxi-data-pipeline/"
    "yellow_tripdata_2026-01.parquet"
)


def conectar_duckdb():
    """
    Crea una conexión con DuckDB en memoria
    y habilita el acceso a archivos remotos.
    """

    conexion = duckdb.connect(database=":memory:")

    # Instala la extensión necesaria para acceder
    # a archivos mediante HTTP y HTTPS.
    conexion.execute("INSTALL httpfs;")

    # Carga la extensión en la conexión actual.
    conexion.execute("LOAD httpfs;")

    return conexion


def extraer_datos() -> pd.DataFrame:
    """
    Extrae los registros del dataset NYC Taxi
    desde Amazon S3 y devuelve un DataFrame.
    """

    conexion = conectar_duckdb()

    try:

        # Consulta SQL para extraer todos los registros
        # del archivo Parquet.
        consulta = """
            SELECT *
            FROM read_parquet(?)
        """

        # Ejecutamos la consulta y convertimos
        # el resultado en un DataFrame de Pandas.
        df = conexion.execute(
            consulta,
            [S3_URL]
        ).df()

        return df

    finally:

        # Cierra la conexión incluso si ocurre un error.
        conexion.close()


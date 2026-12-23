import duckdb
import pandas as pd


# Ubicación del dataset de transacciones
# financieras almacenado en Amazon S3.
S3_URL = (
    "https://portfolio-data-engineering-jose-2026"
    ".s3.us-east-2.amazonaws.com/"
    "credit-card-fraud-pipeline/"
    "creditcard.csv"
)


def conectar_duckdb():
    """
    Crea una conexión temporal con DuckDB
    y habilita el acceso a archivos remotos.
    """

    conexion = duckdb.connect(database=":memory:")

    try:

        # Instalar y cargar la extensión HTTPFS.
        conexion.execute("INSTALL httpfs;")
        conexion.execute("LOAD httpfs;")

        return conexion

    except Exception:

        # Cerrar la conexión si ocurre un error.
        conexion.close()

        raise


def extraer_datos() -> pd.DataFrame:
    """
    Extrae las transacciones financieras
    desde Amazon S3 y devuelve un DataFrame.
    """

    conexion = conectar_duckdb()

    try:

        # Leer todas las columnas del dataset CSV.
        # header indica que existe una fila de encabezados.
        # sample_size permite detectar los tipos de datos.

        consulta = """
            SELECT *
            FROM read_csv(
                ?,
                header = true,
                sample_size = -1
            )
        """

        # Ejecutar la consulta y convertir
        # los resultados en un DataFrame.
        df = conexion.execute(
            consulta,
            [S3_URL]
        ).df()

        return df

    finally:

        # Liberar los recursos de la conexión.
        conexion.close()

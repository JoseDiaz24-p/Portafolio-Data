import duckdb
import pandas as pd

S3_URL = (
    "https://portfolio-data-engineering-jose-2026"
    ".s3.us-east-2.amazonaws.com/"
    "bnpl-data-pipeline/"
    "bnpl_dataset_v2.csv"
)

def conectar_duckdb():

    conexion = duckdb.connect(database=":memory:")
    conexion.execute("INSTALL httpfs;")
    conexion.execute("LOAD httpfs;")

    return conexion

def extraer_datos() -> pd.DataFrame:

    conexion = conectar_duckdb()

    try:
        consulta = """
            SELECT *
            FROM read_csv(?)
        """
        df = conexion.execute(
            consulta,
            [S3_URL]
        ).df()

        return df

    finally:
        conexion.close()


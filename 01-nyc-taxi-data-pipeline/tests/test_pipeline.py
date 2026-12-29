import pandas as pd
import pytest

from src.transform import (
    validar_datos,
    limpiar_datos,
    enriquecer_datos,
    transformar_datos
)

from src import load
from src.analytics import analizar_datos


@pytest.fixture
def dataset_prueba():
    """
    Genera un dataset sintético de cuatro registros.

    Registro 0: viaje normal.
    Registro 1: fechas invertidas.
    Registro 2: duración y distancia cero.
    Registro 3: monto negativo y pasajeros desconocidos.
    """

    return pd.DataFrame({

        "VendorID": [1, 2, 1, 2],

        "tpep_pickup_datetime": pd.to_datetime([
            "2026-01-01 10:00:00",
            "2026-01-01 11:00:00",
            "2026-01-01 12:00:00",
            "2026-01-01 13:00:00"
        ]),

        "tpep_dropoff_datetime": pd.to_datetime([
            "2026-01-01 10:10:00",
            "2026-01-01 10:50:00",
            "2026-01-01 12:00:00",
            "2026-01-01 13:05:00"
        ]),

        "passenger_count": pd.Series(
            [1, 2, 0, None],
            dtype="Int64"
        ),

        "trip_distance": [2.0, 1.0, 0.0, 1.0],

        "RatecodeID": [1, 1, 1, 1],

        "store_and_fwd_flag": ["N", "N", "N", "N"],

        "PULocationID": [100, 101, 102, 103],

        "DOLocationID": [110, 111, 112, 113],

        "payment_type": [1, 2, 3, 4],

        "fare_amount": [15.0, 10.0, 0.0, -8.0],

        "extra": [0.0, 0.0, 0.0, 0.0],

        "mta_tax": [0.0, 0.0, 0.0, 0.0],

        "tip_amount": [5.0, 0.0, 0.0, -2.0],

        "tolls_amount": [0.0, 0.0, 0.0, 0.0],

        "improvement_surcharge": [
            0.0, 0.0, 0.0, 0.0
        ],

        "total_amount": [20.0, 10.0, 0.0, -10.0],

        "congestion_surcharge": [
            0.0, 0.0, 0.0, 0.0
        ],

        "Airport_fee": [0.0, 0.0, 0.0, 0.0],

        "cbd_congestion_fee": [
            0.0, 0.0, 0.0, 0.0
        ]

    })


def test_validar_esquema_correcto(dataset_prueba):
    """
    Comprueba que un dataset válido
    supere la validación sin errores.
    """

    validar_datos(dataset_prueba)


def test_detectar_columnas_faltantes(dataset_prueba):
    """
    Comprueba que se detecten columnas faltantes.
    """

    df = dataset_prueba.drop(columns=["VendorID"])

    with pytest.raises(ValueError):

        validar_datos(df)


def test_detectar_dataset_vacio():
    """
    Comprueba que se rechacen datasets vacíos.
    """

    df = pd.DataFrame()

    with pytest.raises(ValueError):

        validar_datos(df)


def test_eliminar_fechas_invertidas(dataset_prueba):
    """
    Comprueba que solamente se elimine
    el registro con fechas invertidas.
    """

    df = limpiar_datos(dataset_prueba)

    assert len(df) == 3

    assert (
        df["tpep_dropoff_datetime"]
        >= df["tpep_pickup_datetime"]
    ).all()


def test_calcular_duracion(dataset_prueba):
    """
    Comprueba que la duración del primer viaje
    sea exactamente de diez minutos.
    """

    df = limpiar_datos(dataset_prueba)

    df = enriquecer_datos(df)

    assert df.iloc[0]["trip_duration_minutes"] == 10


def test_conservar_montos_negativos(dataset_prueba):
    """
    Comprueba que los registros negativos
    se conserven y sean identificados.
    """

    df = transformar_datos(dataset_prueba)

    negativos = df.loc[df["monto_total"] < 0]

    assert len(negativos) == 1

    assert negativos["tiene_monto_negativo"].all()


def test_conservar_pasajeros_desconocidos(dataset_prueba):
    """
    Comprueba que los pasajeros desconocidos
    mantengan su valor nulo.
    """

    df = transformar_datos(dataset_prueba)

    assert df["cantidad_pasajeros"].isna().sum() == 1

    assert df["es_pasajero_desconocido"].sum() == 1


def test_detectar_duracion_y_distancia_cero(
    dataset_prueba
):
    """
    Comprueba los indicadores de calidad
    correspondientes a viajes en cero.
    """

    df = transformar_datos(dataset_prueba)

    assert df["es_duracion_cero"].sum() == 1

    assert df["es_distancia_cero"].sum() == 1

    assert df["duracion_distancia_valida"].sum() == 2


def test_transformacion_completa(dataset_prueba):
    """
    Comprueba el resultado final
    del proceso de transformación.
    """

    df = transformar_datos(dataset_prueba)

    assert len(df) == 3

    assert len(df.columns) == 30


def test_carga_y_analisis_local(
    dataset_prueba,
    tmp_path,
    monkeypatch
):
    """
    Comprueba conjuntamente la transformación,
    carga local y consultas analíticas.

    Utiliza una carpeta temporal y no depende de AWS.
    """

    # Forzar el modo local durante la prueba.
    monkeypatch.setenv("LOAD_MODE", "local")

    # Crear un destino temporal para el Parquet.
    archivo = tmp_path / "taxis_prueba.parquet"

    # Reemplazar temporalmente el destino original.
    monkeypatch.setattr(
        load,
        "LOCAL_OUTPUT",
        archivo
    )

    # Transformar los datos.
    df = transformar_datos(dataset_prueba)

    # Generar el archivo Parquet.
    ruta = load.cargar_datos(df)

    # Comprobar que el archivo existe.
    assert archivo.exists()

    # Ejecutar las consultas analíticas.
    resultados = analizar_datos(ruta)

    # Comprobar que se ejecutaron las seis consultas.
    assert len(resultados) == 6

    # Obtener los KPIs generales.
    kpis = resultados["KPIs generales"]

    # Comprobar las métricas esperadas.
    assert kpis.iloc[0]["total_registros"] == 3

    assert kpis.iloc[0][
        "monto_total_registrado_usd"
    ] == pytest.approx(10.0)

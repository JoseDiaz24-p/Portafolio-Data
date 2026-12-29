from pathlib import Path

import pandas as pd
import pytest

import src.load as load_module

from src.transform import transformar_datos
from src.load import cargar_datos
from src.analytics import analizar_datos


# ==========================================
# FIXTURE: DATASET SINTÉTICO
# ==========================================

@pytest.fixture
def dataset_prueba() -> pd.DataFrame:
    """
    Genera un dataset pequeño con la misma
    estructura que el dataset original.

    Contiene:
        - 4 registros.
        - 31 columnas originales.
        - 3 transacciones legítimas.
        - 1 transacción fraudulenta.
        - 1 repetición exacta adicional.
        - 1 transacción con monto cero.

    No requiere conexión a AWS S3.
    """

    datos = {
        "Time": [
            0.0,
            0.0,
            3600.0,
            86400.0
        ]
    }

    # Generar las 28 variables anonimizadas.
    for i in range(1, 29):

        datos[f"V{i}"] = [
            0.1,
            0.1,
            0.2,
            0.3
        ]

    datos["Amount"] = [
        20.0,
        20.0,
        90.0,
        0.0
    ]

    datos["Class"] = [
        0,
        0,
        1,
        0
    ]

    return pd.DataFrame(datos)


# ==========================================
# PRUEBAS DE ESQUEMA
# ==========================================

def test_esquema_correcto(dataset_prueba):
    """
    Verifica que un dataset válido pueda
    transformarse correctamente.
    """

    resultado = transformar_datos(dataset_prueba)

    assert len(resultado) == 4

    assert len(resultado.columns) == 38


def test_detectar_columnas_faltantes(dataset_prueba):
    """
    El pipeline debe rechazar datasets
    sin columnas obligatorias.
    """

    df_invalido = dataset_prueba.drop(
        columns=["Amount"]
    )

    with pytest.raises(ValueError):

        transformar_datos(df_invalido)


def test_detectar_dataset_vacio(dataset_prueba):
    """
    El pipeline debe rechazar un dataset
    sin registros.
    """

    df_vacio = dataset_prueba.iloc[0:0].copy()

    with pytest.raises(ValueError):

        transformar_datos(df_vacio)


def test_detectar_tipo_invalido(dataset_prueba):
    """
    Comprueba que las columnas numéricas
    no admitan valores de texto inválidos.
    """

    dataset_prueba["Amount"] = "invalido"

    with pytest.raises(ValueError):

        transformar_datos(dataset_prueba)


# ==========================================
# PRUEBAS DE INTEGRIDAD
# ==========================================

@pytest.mark.parametrize(
    "columna, valor",
    [
        ("Amount", float("nan")),
        ("V1", float("inf")),
        ("Time", -1.0),
        ("Amount", -100.0),
        ("Class", 2)
    ]
)
def test_detectar_datos_invalidos(
    dataset_prueba,
    columna,
    valor
):
    """
    Comprueba diferentes problemas de integridad:

        - Valores nulos.
        - Valores infinitos.
        - Tiempos negativos.
        - Montos negativos.
        - Etiquetas inválidas.

    Pytest ejecutará esta prueba una vez
    por cada combinación de parámetros.
    """

    dataset_prueba.loc[0, columna] = valor

    with pytest.raises(ValueError):

        transformar_datos(dataset_prueba)


# ==========================================
# PRUEBAS DE ENRIQUECIMIENTO
# ==========================================

def test_variables_temporales(dataset_prueba):
    """
    Comprueba el cálculo correcto de:

        - Minutos transcurridos.
        - Horas relativas.
        - Días relativos.
    """

    resultado = transformar_datos(dataset_prueba)

    assert resultado["minutos_transcurridos"].tolist() == [
        0.0,
        0.0,
        60.0,
        1440.0
    ]

    assert resultado["hora_transcurrida"].tolist() == [
        0,
        0,
        1,
        24
    ]

    assert resultado["dia_transcurrido"].tolist() == [
        1,
        1,
        1,
        2
    ]


def test_clasificacion_transacciones(dataset_prueba):
    """
    Comprueba la generación de las etiquetas
    descriptivas de cada transacción.
    """

    resultado = transformar_datos(dataset_prueba)

    assert resultado["estado_transaccion"].tolist() == [
        "Legitima",
        "Legitima",
        "Fraudulenta",
        "Legitima"
    ]


def test_conservar_montos_cero(dataset_prueba):
    """
    Los montos cero deben conservarse,
    pero deben quedar identificados.
    """

    resultado = transformar_datos(dataset_prueba)

    assert len(resultado) == 4

    assert resultado["es_monto_cero"].sum() == 1

    assert resultado["es_monto_cero"].tolist() == [
        False,
        False,
        False,
        True
    ]


def test_identificar_repeticiones(dataset_prueba):
    """
    Los registros repetidos deben conservarse
    y quedar correctamente identificados.
    """

    resultado = transformar_datos(dataset_prueba)

    assert len(resultado) == 4

    # Dos registros pertenecen al grupo duplicado.
    assert resultado[
        "es_grupo_duplicado_exacto"
    ].sum() == 2

    # Solamente uno es una repetición adicional.
    assert resultado[
        "es_repeticion_exacta"
    ].sum() == 1


def test_conservar_dataset_original(dataset_prueba):
    """
    Verifica que la transformación no modifique
    directamente el DataFrame recibido.
    """

    copia_original = dataset_prueba.copy(deep=True)

    transformar_datos(dataset_prueba)

    pd.testing.assert_frame_equal(
        dataset_prueba,
        copia_original
    )


# ==========================================
# PRUEBA DE INTEGRACIÓN
# TRANSFORMACIÓN + CARGA + ANÁLISIS
# ==========================================

def test_carga_y_analisis_local(
    dataset_prueba,
    tmp_path,
    monkeypatch
):
    """
    Ejecuta las tres etapas sobre datos sintéticos.

    Utiliza un directorio temporal administrado
    por Pytest y evita modificar el archivo
    Parquet real del proyecto.
    """

    # Forzar el almacenamiento local.
    monkeypatch.setenv(
        "LOAD_MODE",
        "local"
    )

    # Redirigir la salida a un directorio temporal.
    destino_temporal = (
        tmp_path / "creditcard_test.parquet"
    )

    monkeypatch.setattr(
        load_module,
        "LOCAL_OUTPUT",
        destino_temporal
    )

    # Transformar el dataset sintético.
    df_transformado = transformar_datos(
        dataset_prueba
    )

    # Guardar los datos en Parquet.
    destino = cargar_datos(
        df_transformado
    )

    # Verificar la existencia del archivo.
    assert Path(destino).exists()

    assert Path(destino) == destino_temporal

    # Ejecutar las consultas SQL.
    resultados = analizar_datos(destino)

    # Comprobar que se ejecutaron seis consultas.
    assert len(resultados) == 6

    # ------------------------------------------
    # VALIDACIÓN DE KPIS
    # ------------------------------------------

    kpis = resultados["kpis_generales"].iloc[0]

    assert int(kpis["total_transacciones"]) == 4

    assert int(kpis["transacciones_legitimas"]) == 3

    assert int(kpis["transacciones_fraudulentas"]) == 1

    assert kpis["tasa_fraude_pct"] == pytest.approx(
        25.0
    )

    assert kpis["monto_total"] == pytest.approx(
        130.0
    )

    assert kpis[
        "monto_transacciones_fraudulentas"
    ] == pytest.approx(90.0)

    # ------------------------------------------
    # VALIDACIÓN DE CALIDAD
    # ------------------------------------------

    calidad = resultados["calidad_datos"].iloc[0]

    assert int(calidad["registros_totales"]) == 4

    assert int(calidad["montos_cero"]) == 1

    assert int(
        calidad["registros_en_grupos_duplicados"]
    ) == 2

    assert int(
        calidad["repeticiones_adicionales"]
    ) == 1

    assert int(calidad["etiquetas_invalidas"]) == 0

    # ------------------------------------------
    # VALIDACIÓN DEL ANÁLISIS DE REPETICIONES
    # ------------------------------------------

    impacto = resultados[
        "impacto_registros_repetidos"
    ].set_index("escenario")

    assert impacto.loc[
        "Dataset completo",
        "total_transacciones"
    ] == 4

    assert impacto.loc[
        "Sin repeticiones adicionales",
        "total_transacciones"
    ] == 3

import duckdb
import numpy as np
import pandas as pd
import pytest

from src.transform import (
    COLUMNAS_REQUERIDAS,
    VALID_REPAYMENT_STATUS,
    transformar_datos,
    validar_datos,
)
from src.load import cargar_datos
from src.analytics import (
    analizar_datos,
    calidad_datos,
    categoria_compra,
    estadisticas_montos,
    estados,
    kpis_generales,
    proveedores,
)


@pytest.fixture
def df_base_sintetico() -> pd.DataFrame:
    """Dataset sintético base válido con las 13 columnas originales."""
    return pd.DataFrame(
        {
            "Transaction_ID": ["TX001", "TX002", "TX003"],
            "Customer_Age": [24, 35, 52],
            "Gender": ["Female", "Male", "Non-Binary"],
            "Annual_Income": [30000.0, 55000.0, 80000.0],
            "Credit_Score": [650, 710, 580],
            "Purchase_Category": ["Electronics", "Fashion", "Home"],
            "BNPL_Provider": ["Klarna", "Affirm", "Afterpay"],
            "Purchase_Amount": [150.0, 320.5, 90.0],
            "Repayment_Status": ["Paid On Time", "Late Payment", "Defaulted"],
            "Device_Type": ["Mobile", "Desktop", "Mobile"],
            "Connection_Type": ["WiFi", "4G", "WiFi"],
            "Checkout_Time_Seconds": [45, 60, 30],
            "Browser": ["Chrome", "Firefox", "Safari"],
        }
    )


def test_01_esquema_correcto(df_base_sintetico):
    """TEST-01: Esquema correcto -> Validación exitosa."""
    assert validar_datos(df_base_sintetico) is None


def test_02_columna_obligatoria_faltante(df_base_sintetico):
    """TEST-02: Columna obligatoria faltante -> Lanza ValueError."""
    df_incompleto = df_base_sintetico.drop(columns=["Purchase_Amount"])
    with pytest.raises(ValueError, match="Columnas faltantes"):
        validar_datos(df_incompleto)


def test_03_dataset_vacio():
    """TEST-03: Dataset vacío -> Lanza ValueError."""
    df_vacio = pd.DataFrame(columns=COLUMNAS_REQUERIDAS)
    with pytest.raises(ValueError, match="vacío"):
        validar_datos(df_vacio)


def test_04_duplicados_exactos(df_base_sintetico):
    """TEST-04: Duplicados exactos (13 columnas iguales) -> Elimina repeticiones adicionales."""
    fila_duplicada = df_base_sintetico.iloc[[0]].copy()
    df_con_duplicado = pd.concat([df_base_sintetico, fila_duplicada], ignore_index=True)

    resultado = transformar_datos(df_con_duplicado)
    assert len(resultado) == len(df_base_sintetico)


def test_05_ids_repetidos_con_informacion_diferente(df_base_sintetico):
    """TEST-05: Filas idénticas en las 9 columnas finales pero distintas en Browser -> Conserva ambas."""
    fila_distinta_solo_en_browser = df_base_sintetico.iloc[[0]].copy()
    fila_distinta_solo_en_browser["Browser"] = "Firefox"  # Única diferencia, columna luego excluida

    df_prueba = pd.concat([df_base_sintetico, fila_distinta_solo_en_browser], ignore_index=True)
    resultado = transformar_datos(df_prueba)

    assert len(resultado) == len(df_base_sintetico) + 1
    assert (resultado["id_transaccion"] == "TX001").sum() == 2


def test_06_genero_nulo(df_base_sintetico):
    """TEST-06: Género nulo -> Conservación del registro."""
    df_base_sintetico.loc[0, "Gender"] = np.nan
    resultado = transformar_datos(df_base_sintetico)

    assert len(resultado) == 3
    assert pd.isna(resultado.loc[0, "genero"])


def test_07_ingreso_anual_igual_a_cero(df_base_sintetico):
    """TEST-07: Ingreso anual igual a cero -> Conservación del registro."""
    df_base_sintetico.loc[1, "Annual_Income"] = 0.0
    resultado = transformar_datos(df_base_sintetico)

    assert len(resultado) == 3
    assert resultado.loc[1, "ingreso_anual"] == 0.0


def test_08_identificador_desconocido(df_base_sintetico):
    """TEST-08: Identificador desconocido -> Etiquetado como 'SIN_ID'."""
    df_base_sintetico.loc[0, "Transaction_ID"] = np.nan
    df_base_sintetico.loc[1, "Transaction_ID"] = "   "

    resultado = transformar_datos(df_base_sintetico)

    assert len(resultado) == 3
    assert resultado.loc[0, "id_transaccion"] == "SIN_ID"
    assert resultado.loc[1, "id_transaccion"] == "SIN_ID"
    assert resultado.loc[2, "id_transaccion"] == "TX003"


def test_09_valores_infinitos(df_base_sintetico):
    """TEST-09: Valores infinitos -> Convertidos a NaN; filtra en críticas y conserva en no críticas."""
    df_base_sintetico.loc[0, "Annual_Income"] = np.inf
    df_base_sintetico.loc[1, "Purchase_Amount"] = -np.inf

    resultado = transformar_datos(df_base_sintetico)

    assert len(resultado) == 2
    assert pd.isna(resultado.loc[0, "ingreso_anual"])
    assert "TX002" not in resultado["id_transaccion"].values


def test_10_estados_de_pago(df_base_sintetico):
    """TEST-10: Estados de pago -> Conservación de los tres estados válidos."""
    fila_invalida = df_base_sintetico.iloc[[0]].copy()
    fila_invalida["Transaction_ID"] = "TX999"
    fila_invalida["Repayment_Status"] = "Cancelled"

    df_prueba = pd.concat([df_base_sintetico, fila_invalida], ignore_index=True)
    resultado = transformar_datos(df_prueba)

    assert len(resultado) == 3
    assert set(resultado["estado_pago_original"].unique()) == set(VALID_REPAYMENT_STATUS)
    assert set(resultado["estado_pago"].unique()) == {"Al Día", "Pago Tardío", "Incumplimiento"}


def test_11_seleccion_columnas(df_base_sintetico):
    """TEST-11: Selección de columnas -> Estructura final correcta en español."""
    resultado = transformar_datos(df_base_sintetico)
    columnas_esperadas = [
        "id_transaccion",
        "edad_cliente",
        "genero",
        "ingreso_anual",
        "puntaje_crediticio",
        "categoria_compra",
        "proveedor_bnpl",
        "monto_compra",
        "estado_pago_original",
        "rango_edad",
        "estado_pago",
    ]

    assert list(resultado.columns) == columnas_esperadas
    assert "Browser" not in resultado.columns


def test_12_integridad_dataframe_original(df_base_sintetico):
    """TEST-12: Integridad del DataFrame original -> Sin modificaciones."""
    copia_intacta = df_base_sintetico.copy(deep=True)
    _ = transformar_datos(df_base_sintetico)

    pd.testing.assert_frame_equal(df_base_sintetico, copia_intacta)


def test_13_carga_parquet(df_base_sintetico, tmp_path, monkeypatch):
    """TEST-13: Carga en Parquet usando cargar_datos() -> Modo local, ZSTD y validación post-carga."""
    df_limpio = transformar_datos(df_base_sintetico)
    ruta_salida = tmp_path / "bnpl_cargado.parquet"

    # Forzamos ejecución en modo local apuntando a tmp_path sin tocar la nube
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("AWS_ACCESS_KEY_ID", raising=False)
    monkeypatch.delenv("GCS_BUCKET", raising=False)
    monkeypatch.setattr("src.load.determinar_destino", lambda *args, **kwargs: str(ruta_salida))

    ruta_generada = cargar_datos(df_limpio)
    assert str(ruta_generada) == str(ruta_salida)
    assert ruta_salida.exists()

    # Verificamos compresión ZSTD y conteo de registros directamente con DuckDB
    con = duckdb.connect(":memory:")
    try:
        compresion = con.execute(
            "SELECT DISTINCT compression FROM parquet_metadata(?)",
            [str(ruta_salida)],
        ).fetchone()[0]
        conteo = con.execute(
            "SELECT COUNT(*) FROM read_parquet(?)",
            [str(ruta_salida)],
        ).fetchone()[0]

        assert compresion == "ZSTD"
        assert conteo == len(df_limpio)
    finally:
        con.close()


def test_14_consultas_analiticas(df_base_sintetico, tmp_path, monkeypatch):
    """TEST-14: Consultas analíticas y analizar_datos() -> Seis resultados coherentes y montos exactos."""
    # Construimos el escenario exacto de 5 filas con montos: 150.0, 320.5, 90.0, 150.0, 320.5
    # Suma = 1031.00 | Promedio = 206.20 | Min = 90.00 | Max = 320.50 | Mediana = 150.00
    df_escenario = pd.concat(
        [df_base_sintetico, df_base_sintetico.iloc[[0, 1]].copy()],
        ignore_index=True,
    )
    df_escenario.loc[3, "Transaction_ID"] = "TX004"
    df_escenario.loc[4, "Transaction_ID"] = "TX005"

    df_limpio = transformar_datos(df_escenario)
    ruta_parquet = str(tmp_path / "analytics_test.parquet")

    monkeypatch.setenv("LOAD_MODE", "local")
    monkeypatch.setattr("src.load.determinar_destino", lambda *args, **kwargs: ruta_parquet)
    cargar_datos(df_limpio)

    # Ejecutamos la función principal analizar_datos()
    resultados_pipeline = analizar_datos(ruta_parquet)
    assert len(resultados_pipeline) == 6

    con = duckdb.connect(":memory:")
    try:
        df_kpis = kpis_generales(con, ruta_parquet)
        df_estados = estados(con, ruta_parquet)
        df_prov = proveedores(con, ruta_parquet)
        df_cat = categoria_compra(con, ruta_parquet)
        df_stats = estadisticas_montos(con, ruta_parquet)
        df_calidad = calidad_datos(con, ruta_parquet)

        # Validación de KPIs generales y montos exactos
        assert df_kpis.loc[0, "total_operaciones"] == 5
        assert df_kpis.loc[0, "monto_total"] == pytest.approx(1031.00)
        assert df_kpis.loc[0, "monto_promedio"] == pytest.approx(206.20)

        # Validación de estadísticas de montos exactas
        assert df_stats.loc[0, "monto_minimo"] == pytest.approx(90.00)
        assert df_stats.loc[0, "monto_maximo"] == pytest.approx(320.50)
        assert df_stats.loc[0, "monto_promedio"] == pytest.approx(206.20)
        assert df_stats.loc[0, "monto_mediana"] == pytest.approx(150.00)

        # Coherencia de agrupaciones
        assert df_estados["cantidad"].sum() == 5
        assert df_estados["porcentaje_estado"].sum() == pytest.approx(100.0, abs=0.1)
        assert df_prov["cantidad_operaciones"].sum() == 5
        assert df_cat["cantidad_operaciones"].sum() == 5
        assert df_calidad.loc[0, "total_registros"] == 5
    finally:
        con.close()


def test_15_identificadores_desconocidos_en_auditoria(df_base_sintetico, tmp_path, monkeypatch):
    """
    TEST-15: Escenario simultáneo con:
    - 2 identificadores desconocidos ('SIN_ID')
    - 1 identificador real único ('TX002')
    - 1 identificador real repetido ('TX001' aparece 2 veces -> 1 repetición real)
    """
    df_escenario = pd.concat(
        [df_base_sintetico, df_base_sintetico.iloc[[0]].copy()],
        ignore_index=True,
    )
    # 4 registros en total:
    df_escenario.loc[0, "Transaction_ID"] = "TX001"
    df_escenario.loc[1, "Transaction_ID"] = "TX002"
    df_escenario.loc[2, "Transaction_ID"] = np.nan   # Se transformará a 'SIN_ID'
    df_escenario.loc[3, "Transaction_ID"] = ""       # Se transformará a 'SIN_ID'
    # Agregamos una 5ta fila con 'TX001' y monto distinto para que sea un ID real repetido
    fila_tx001_rep = df_base_sintetico.iloc[[0]].copy()
    fila_tx001_rep["Purchase_Amount"] = 250.0
    df_escenario = pd.concat([df_escenario, fila_tx001_rep], ignore_index=True)

    df_limpio = transformar_datos(df_escenario)
    ruta_parquet = str(tmp_path / "auditoria_sin_id.parquet")

    monkeypatch.setenv("LOAD_MODE", "local")
    monkeypatch.setattr("src.load.determinar_destino", lambda *args, **kwargs: ruta_parquet)
    cargar_datos(df_limpio)

    con = duckdb.connect(":memory:")
    try:
        df_calidad = calidad_datos(con, ruta_parquet)

        assert df_calidad.loc[0, "total_registros"] == 5
        assert df_calidad.loc[0, "ids_desconocidos"] == 2
        assert df_calidad.loc[0, "identificadores_repetidos_reales"] == 1
    finally:
        con.close()

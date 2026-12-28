import pandas as pd


# Generar automáticamente las 31 columnas esperadas.
COLUMNAS_REQUERIDAS = (
    ["Time"]
    + [f"V{i}" for i in range(1, 29)]
    + ["Amount", "Class"]
)


def validar_datos(df: pd.DataFrame):
    """
    Comprueba que el dataset no esté vacío,
    que tenga todas las columnas requeridas
    y que sus variables sean numéricas.
    """

    if df.empty:
        raise ValueError("El dataset está vacío.")

    # Identificar columnas faltantes.
    columnas_faltantes = [
        columna
        for columna in COLUMNAS_REQUERIDAS
        if columna not in df.columns
    ]

    if columnas_faltantes:
        raise ValueError(
            f"Columnas faltantes: {columnas_faltantes}"
        )

    # Verificar que las columnas sean numéricas.
    columnas_invalidas = [
        columna
        for columna in COLUMNAS_REQUERIDAS
        if not pd.api.types.is_numeric_dtype(df[columna])
    ]

    if columnas_invalidas:
        raise ValueError(
            f"Columnas no numéricas: {columnas_invalidas}"
        )

    print("Validación del esquema exitosa.")


def diagnosticar_datos(df: pd.DataFrame):
    """
    Realiza una auditoría de calidad
    sobre las transacciones financieras.
    """

    print("\n========== DIAGNÓSTICO DE DATOS ==========")

    print(f"Registros totales: {len(df):,}")

    print(f"Columnas totales: {len(df.columns)}")


    # ==========================================
    # 1. VALORES NULOS
    # ==========================================

    print("\n[1] VALORES NULOS")

    nulos = df.isna().sum()

    print(nulos)

    print(f"Total de valores nulos: {nulos.sum():,}")


    # ==========================================
    # 2. REGISTROS DUPLICADOS
    # ==========================================

    print("\n[2] REGISTROS DUPLICADOS")

    duplicados = df.duplicated().sum()

    print(f"Duplicados encontrados: {duplicados:,}")

    # Examinar todas las filas pertenecientes
    # a grupos de registros idénticos.
    registros_repetidos = df.loc[
        df.duplicated(keep=False)
    ]

    print("\nDistribución de registros repetidos por clase:")

    print(
        registros_repetidos["Class"].value_counts(
            dropna=False
        )
    )


    # ==========================================
    # 3. VALORES NEGATIVOS
    # ==========================================

    print("\n[3] VALORES NEGATIVOS")

    columnas_numericas = [
        "Time",
        "Amount"
    ]

    for columna in columnas_numericas:
        negativos = (df[columna] < 0).sum()
        print(f"{columna}: {negativos:,}")


    # ==========================================
    # 4. VALORES INFINITOS
    # ==========================================

    print("\n[4] VALORES INFINITOS")

    infinitos = df[COLUMNAS_REQUERIDAS].isin([
        float("inf"),
        float("-inf")
    ]).sum()

    print(f"Total de valores infinitos: {infinitos.sum():,}")


    # ==========================================
    # 5. ETIQUETAS DE FRAUDE
    # ==========================================

    print("\n[5] DISTRIBUCIÓN DE CLASES")

    legitimas = (df["Class"] == 0).sum()

    fraudulentas = (df["Class"] == 1).sum()

    clases_invalidas = (
        df["Class"].notna()
        & ~df["Class"].isin([0, 1])
    ).sum()

    print(f"Transacciones legítimas: {legitimas:,}")

    print(f"Transacciones fraudulentas: {fraudulentas:,}")

    print(f"Etiquetas inválidas: {clases_invalidas:,}")

    # Calcular la proporción de fraudes entre
    # las transacciones con una etiqueta válida.
    total_clases_validas = legitimas + fraudulentas

    if total_clases_validas > 0:
        tasa_fraude = (
            fraudulentas / total_clases_validas
        ) * 100

        print(f"Tasa de fraude: {tasa_fraude:.4f}%")


    # ==========================================
    # 6. ANÁLISIS DE MONTOS
    # ==========================================

    print("\n[6] ESTADÍSTICAS DE MONTOS")

    print(f"Monto mínimo: {df['Amount'].min():,.2f}")

    print(f"Monto máximo: {df['Amount'].max():,.2f}")

    print(f"Monto promedio: {df['Amount'].mean():,.2f}")

    print(f"Monto mediano: {df['Amount'].median():,.2f}")

    print(f"Monto total: {df['Amount'].sum():,.2f}")


    # ==========================================
    # 7. VALORES EN CERO
    # ==========================================

    print("\n[7] VALORES EN CERO")

    for columna in ["Time", "Amount"]:
        cantidad = (df[columna] == 0).sum()
        print(f"{columna}: {cantidad:,}")


    # ==========================================
    # 8. COBERTURA TEMPORAL
    # ==========================================

    print("\n[8] COBERTURA TEMPORAL")

    tiempo_minimo = df["Time"].min()

    tiempo_maximo = df["Time"].max()

    duracion_horas = (
        tiempo_maximo - tiempo_minimo
    ) / 3600

    print(f"Tiempo mínimo: {tiempo_minimo:,.2f} segundos")

    print(f"Tiempo máximo: {tiempo_maximo:,.2f} segundos")

    print(f"Duración del dataset: {duracion_horas:.2f} horas")


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Verifica la integridad de las transacciones
    antes de continuar con la transformación.

    No modifica ni elimina registros válidos.
    """

    print("\n========== LIMPIEZA DE DATOS ==========")

    df = df.copy()

    registros_iniciales = len(df)

    # Verificar que las columnas requeridas
    # no contengan valores nulos.
    if df[COLUMNAS_REQUERIDAS].isna().any().any():
        raise ValueError(
            "Se encontraron valores nulos."
        )

    # Verificar que no existan valores infinitos.
    if df[COLUMNAS_REQUERIDAS].isin([
        float("inf"),
        float("-inf")
    ]).any().any():
        raise ValueError(
            "Se encontraron valores infinitos."
        )

    # Verificar que los tiempos no sean negativos.
    if (df["Time"] < 0).any():
        raise ValueError(
            "Se encontraron tiempos negativos."
        )

    # Verificar que los montos no sean negativos.
    if (df["Amount"] < 0).any():
        raise ValueError(
            "Se encontraron montos negativos."
        )

    # Verificar las etiquetas de clasificación.
    if not df["Class"].isin([0, 1]).all():
        raise ValueError(
            "Se encontraron etiquetas de fraude inválidas."
        )

    print(f"Registros iniciales: {registros_iniciales:,}")

    print(f"Registros conservados: {len(df):,}")

    print("Controles de integridad superados.")

    return df


def enriquecer_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Genera variables temporales, etiquetas
    descriptivas e indicadores de calidad.
    """

    print("\n========== ENRIQUECIMIENTO DE DATOS ==========")

    # 1. Convertir el tiempo transcurrido
    # de segundos a minutos.
    df["elapsed_minutes"] = df["Time"] / 60

    # 2. Obtener el índice de hora transcurrida.
    df["elapsed_hour"] = (
        df["Time"] // 3600
    ).astype("int64")

    # 3. Identificar el día relativo
    # dentro del periodo observado.
    df["elapsed_day"] = (
        (df["Time"] // 86400) + 1
    ).astype("int64")

    # 4. Generar una etiqueta descriptiva
    # utilizando la clasificación original.
    df["transaction_status"] = df["Class"].map({
        0: "Legitima",
        1: "Fraudulenta"
    })

    # 5. Identificar transacciones de monto cero.
    df["is_zero_amount"] = (
        df["Amount"] == 0
    )

    # 6. Marcar todas las filas pertenecientes
    # a grupos de registros idénticos.
    df["is_exact_duplicate_group"] = df.duplicated(
        subset=COLUMNAS_REQUERIDAS,
        keep=False
    )

    # 7. Marcar las repeticiones adicionales,
    # conservando la primera aparición.
    df["is_repeat_exact"] = df.duplicated(
        subset=COLUMNAS_REQUERIDAS,
        keep="first"
    )

    print("Variables analíticas generadas correctamente.")

    print(
        f"Registros pertenecientes a grupos duplicados: "
        f"{df['is_exact_duplicate_group'].sum():,}"
    )

    print(
        f"Repeticiones adicionales: "
        f"{df['is_repeat_exact'].sum():,}"
    )

    return df


def renombrar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Traduce los nombres de las columnas del DataFrame final a español.
    """
    traduccion_columnas = {
        # Columnas originales (V1-V28 se mantienen por estándar PCA)
        "Time": "tiempo_segundos",
        "Amount": "monto",
        "Class": "clase_fraude",

        # Columnas generadas en enriquecer_datos
        "elapsed_minutes": "minutos_transcurridos",
        "elapsed_hour": "hora_transcurrida",
        "elapsed_day": "dia_transcurrido",
        "transaction_status": "estado_transaccion",
        "is_zero_amount": "es_monto_cero",
        "is_exact_duplicate_group": "es_grupo_duplicado_exacto",
        "is_repeat_exact": "es_repeticion_exacta"
    }

    df = df.rename(columns=traduccion_columnas)
    print("Columnas renombradas a español correctamente.")
    return df


def transformar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Coordina todas las etapas del proceso
    de transformación de datos financieros.
    """

    print("\n[1/5] Validando datos...")
    validar_datos(df)

    print("\n[2/5] Diagnosticando calidad...")
    diagnosticar_datos(df)

    print("\n[3/5] Verificando integridad...")
    df = limpiar_datos(df)

    print("\n[4/5] Enriqueciendo datos...")
    df = enriquecer_datos(df)

    print("\n[5/5] Renombrando columnas a español...")
    df = renombrar_columnas(df)

    print("\n========== TRANSFORMACIÓN FINALIZADA ==========")

    print(f"Registros finales: {len(df):,}")

    print(f"Columnas finales: {len(df.columns)}")

    return df

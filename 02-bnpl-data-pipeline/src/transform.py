import pandas as pd
import numpy as np

# Columnas requeridas del dataset original
COLUMNAS_REQUERIDAS = [
    "Transaction_ID",
    "Customer_Age",
    "Gender",
    "Annual_Income",
    "Credit_Score",
    "Purchase_Category",
    "BNPL_Provider",
    "Purchase_Amount",
    "Repayment_Status"
]

# Estados de pago válidos
VALID_REPAYMENT_STATUS = ["Paid On Time", "Late Payment", "Defaulted"]


def validar_datos(df: pd.DataFrame) -> None:
    if df.empty:
        raise ValueError("El dataset está vacío.")

    # Solo valida el esquema sobre df.columns, sin transformar el DataFrame
    columnas_faltantes = [
        columna for columna in COLUMNAS_REQUERIDAS
        if columna not in df.columns
    ]
    if columnas_faltantes:
        raise ValueError(f"Columnas faltantes: {columnas_faltantes}")

    print("Validación del esquema exitosa.")


def renombrar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Traduce los nombres de las columnas originales del DataFrame a español.
    """
    traduccion_columnas = {
        "Transaction_ID": "id_transaccion",
        "Customer_Age": "edad_cliente",
        "Gender": "genero",
        "Annual_Income": "ingreso_anual",
        "Credit_Score": "puntaje_crediticio",
        "Purchase_Category": "categoria_compra",
        "BNPL_Provider": "proveedor_bnpl",
        "Purchase_Amount": "monto_compra",
        "Repayment_Status": "estado_pago_original"
    }

    df = df.rename(columns=traduccion_columnas)
    print("Columnas renombradas a español correctamente.")
    return df


def transformar_datos(df: pd.DataFrame) -> pd.DataFrame:
    print("Validando, limpiando y transformando datos BNPL...")
    validar_datos(df)

    # 1. Auditoría inicial de estructura, duplicados e infinitos numéricos originales
    registros_iniciales = len(df)
    columnas_iniciales = list(df.columns)
    nulos_por_columna = df.isna().sum().to_dict()
    duplicados_exactos = df.duplicated().sum()
    ids_repetidos = df.duplicated(subset=["Transaction_ID"]).sum()
    infinitos_iniciales = np.isinf(df.select_dtypes(include=[np.number])).sum().sum()

    # 2. Eliminar duplicados exactos comparando todas las columnas originales
    antes = len(df)
    df = df.drop_duplicates()
    elim_duplicados = antes - len(df)

    # Seleccionar solo las columnas requeridas y conservar el resultado
    df = df[COLUMNAS_REQUERIDAS].copy()

    # 3. Convertir columnas numéricas y detectar infinitos tras la conversión (incluye texto "inf")
    columnas_numericas = [
        "Customer_Age",
        "Annual_Income",
        "Credit_Score",
        "Purchase_Amount"
    ]
    for columna in columnas_numericas:
        df[columna] = pd.to_numeric(df[columna], errors="coerce")

    infinitos_post_conversion = np.isinf(df[columnas_numericas]).sum().sum()
    df[columnas_numericas] = df[columnas_numericas].replace([np.inf, -np.inf], np.nan)

    # 4. Limpiar columnas de texto (convierte "", "nan", "None" a pd.NA)
    columnas_texto = [
        "Transaction_ID", "Gender", "Purchase_Category",
        "BNPL_Provider", "Repayment_Status"
    ]
    for columna in columnas_texto:
        df[columna] = df[columna].astype("string").str.strip()
        df[columna] = df[columna].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    # Decisión sobre Transaction_ID nulo: Se conservan estos registros marcándolos como
    # "SIN_ID" (incompletos), ya que Transaction_ID no es clave primaria única y los
    # análisis agregados (riesgo por edad, proveedor y categoría) no dependen de este campo.
    ids_nulos = df["Transaction_ID"].isna().sum()
    df["Transaction_ID"] = df["Transaction_ID"].fillna("SIN_ID")

    # 5. Auditoría de reglas de negocio antes de filtrar
    edades_invalidas = ((df["Customer_Age"] < 18) | (df["Customer_Age"] > 100)).sum()
    compras_invalidas = (df["Purchase_Amount"] <= 0).sum()
    estados_invalidos = (~df["Repayment_Status"].isin(VALID_REPAYMENT_STATUS)).sum()

    print("\n--- AUDITORÍA INICIAL Y REGLAS DE NEGOCIO ---")
    print(f"Columnas iniciales ({len(columnas_iniciales)}): {columnas_iniciales}")
    print(f"Valores nulos por columna: {nulos_por_columna}")
    print(f"Duplicados exactos: {duplicados_exactos} | Identificadores repetidos: {ids_repetidos}")
    print(
        f"Valores infinitos -> Iniciales: {infinitos_iniciales} | "
        f"Tras conversión numérica: {infinitos_post_conversion}"
    )
    print(
        f"Reglas de negocio -> Edades inválidas: {edades_invalidas} | "
        f"Compras inválidas: {compras_invalidas} | "
        f"Estados inválidos: {estados_invalidos} | "
        f"Transaction_ID marcados como 'SIN_ID': {ids_nulos}"
    )

    # 6. Filtrar registros válidos (se excluyen nulos en las variables críticas del análisis)
    antes = len(df)
    df = df.dropna(subset=["Customer_Age", "Purchase_Amount", "Repayment_Status"])
    elim_nulos_criticos = antes - len(df)

    antes = len(df)
    df = df[(df["Customer_Age"] >= 18) & (df["Customer_Age"] <= 100)]
    elim_edades = antes - len(df)

    antes = len(df)
    df = df[df["Purchase_Amount"] > 0]
    elim_compras = antes - len(df)

    antes = len(df)
    df = df[df["Repayment_Status"].isin(VALID_REPAYMENT_STATUS)].copy()
    elim_estados = antes - len(df)

    # 7. Feature Engineering (solo categorías respaldadas por el análisis descriptivo)
    bins_edad = [18, 26, 41, 61, float("inf")]
    labels_edad = [
        "Joven (18-25)",
        "Adulto Joven (26-40)",
        "Adulto (41-60)",
        "Senior (>60)"
    ]
    df["rango_edad"] = pd.cut(
        df["Customer_Age"],
        bins=bins_edad,
        labels=labels_edad,
        right=False
    )

    df["estado_pago"] = df["Repayment_Status"].map(
        {
            "Paid On Time": "Al Día",
            "Late Payment": "Pago Tardío",
            "Defaulted": "Incumplimiento"
        }
    )

    # 8. Renombrar columnas al español para el DataFrame de salida
    df = renombrar_columnas(df)

    # 9. Resumen final de auditoría
    registros_finales = len(df)
    registros_eliminados = registros_iniciales - registros_finales
    columnas_finales = list(df.columns)
    porcentaje_conservacion = (
        (registros_finales / registros_iniciales) * 100
        if registros_iniciales > 0 else 0.0
    )

    print("\n--- RESUMEN FINAL DE AUDITORÍA ---")
    print(
        f"Eliminados por motivo -> Duplicados exactos: {elim_duplicados} | "
        f"Nulos críticos: {elim_nulos_criticos} | Edad inválida: {elim_edades} | "
        f"Compra inválida: {elim_compras} | Estado inválido: {elim_estados}"
    )
    print(f"Columnas finales ({len(columnas_finales)}): {columnas_finales}")
    print(
        f"Transformación completada. Filas válidas: {registros_finales}/{registros_iniciales} "
        f"({porcentaje_conservacion:.2f}% conservado) | Total eliminadas: {registros_eliminados}\n"
    )

    return df

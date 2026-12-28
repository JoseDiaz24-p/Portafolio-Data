import pandas as pd


# Columnas que debe contener el dataset original.
COLUMNAS_REQUERIDAS = [
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "RatecodeID",
    "store_and_fwd_flag",
    "PULocationID",
    "DOLocationID",
    "payment_type",
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "Airport_fee",
    "cbd_congestion_fee"
]


def validar_datos(df: pd.DataFrame):
    """
    Verifica que el dataset contenga todas
    las columnas requeridas y no esté vacío.
    """

    if df.empty:
        raise ValueError("El dataset está vacío.")

    # Identificar columnas que no existen.
    columnas_faltantes = [
        columna
        for columna in COLUMNAS_REQUERIDAS
        if columna not in df.columns
    ]

    if columnas_faltantes:

        raise ValueError(
            f"Columnas faltantes: {columnas_faltantes}"
        )

    print("Validación del esquema exitosa.")


def diagnosticar_datos(df: pd.DataFrame):
    """
    Identifica problemas de calidad antes
    de realizar modificaciones al dataset.
    """

    print("\n========== DIAGNÓSTICO DE DATOS ==========")

    print(f"Registros totales: {len(df):,}")

    # 1. Identificar valores nulos por columna.
    print("\n[1] VALORES NULOS")

    nulos = df.isna().sum()

    print(nulos)


    # 2. Identificar registros completamente duplicados.
    print("\n[2] REGISTROS DUPLICADOS")

    duplicados = df.duplicated().sum()

    print(f"Duplicados encontrados: {duplicados:,}")


    # 3. Identificar valores numéricos negativos.
    print("\n[3] VALORES NEGATIVOS")

    columnas_numericas = [
        "passenger_count",
        "trip_distance",
        "fare_amount",
        "total_amount",
        "tip_amount",
        "tolls_amount"
    ]

    for columna in columnas_numericas:

        negativos = (df[columna] < 0).sum()

        print(f"{columna}: {negativos:,}")


    # 4. Identificar inconsistencias temporales.
    print("\n[4] INCONSISTENCIAS TEMPORALES")

    fechas_invertidas = (
        df["tpep_dropoff_datetime"]
        < df["tpep_pickup_datetime"]
    ).sum()

    print(f"Fechas invertidas: {fechas_invertidas:,}")


    duracion_cero = (
        df["tpep_dropoff_datetime"]
        == df["tpep_pickup_datetime"]
    ).sum()

    print(f"Viajes con duración cero: {duracion_cero:,}")


    # 5. Identificar valores en cero.
    print("\n[5] VALORES EN CERO")

    columnas_cero = [
        "passenger_count",
        "trip_distance",
        "fare_amount",
        "total_amount"
    ]

    for columna in columnas_cero:

        cantidad = (df[columna] == 0).sum()

        print(f"{columna}: {cantidad:,}")


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Elimina registros con inconsistencias
    temporales que impiden analizar el viaje.
    """

    print("\n========== LIMPIEZA DE DATOS ==========")

    registros_iniciales = len(df)

    # Verificar que ambas fechas estén presentes
    # y que el término no sea anterior al inicio.
    fechas_validas = (
        df["tpep_pickup_datetime"].notna()
        & df["tpep_dropoff_datetime"].notna()
        & (
            df["tpep_dropoff_datetime"]
            >= df["tpep_pickup_datetime"]
        )
    )

    # Conservar solamente los registros con fechas válidas.
    df = df.loc[fechas_validas].copy()

    # Calcular la cantidad de registros eliminados.
    registros_eliminados = registros_iniciales - len(df)

    print(f"Registros iniciales: {registros_iniciales:,}")

    print(f"Registros eliminados: {registros_eliminados:,}")

    print(f"Registros conservados: {len(df):,}")

    return df

def enriquecer_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Genera variables analíticas e indicadores
    para identificar problemas de calidad.
    """

    print("\n========== ENRIQUECIMIENTO DE DATOS ==========")

    # 1. Calcular la duración de cada viaje en minutos.
    df["trip_duration_minutes"] = (
        df["tpep_dropoff_datetime"]
        - df["tpep_pickup_datetime"]
    ).dt.total_seconds() / 60


    # 2. Extraer la fecha de inicio del viaje.
    df["pickup_date"] = (
        df["tpep_pickup_datetime"].dt.normalize()
    )


    # 3. Extraer la hora de inicio del viaje.
    df["pickup_hour"] = (
        df["tpep_pickup_datetime"].dt.hour
    )


    # 4. Extraer el día de la semana.
    df["pickup_day_of_week"] = (
        df["tpep_pickup_datetime"].dt.day_name()
    )


    # 5. Identificar viajes con duración cero.
    df["is_zero_duration"] = (
        df["trip_duration_minutes"] == 0
    )


    # 6. Identificar viajes con distancia cero.
    df["is_zero_distance"] = (
        df["trip_distance"] == 0
    )


    # 7. Identificar montos monetarios negativos.
    columnas_monetarias = [
        "fare_amount",
        "extra",
        "mta_tax",
        "tip_amount",
        "tolls_amount",
        "improvement_surcharge",
        "total_amount",
        "congestion_surcharge",
        "Airport_fee",
        "cbd_congestion_fee"
    ]

    df["has_negative_amount"] = (
        df[columnas_monetarias] < 0
    ).any(axis=1)


    # 8. Identificar pasajeros desconocidos.
    df["is_passenger_unknown"] = (
        df["passenger_count"].isna()
    )


    # 9. Identificar registros con cero pasajeros.
    df["is_zero_passengers"] = (
        df["passenger_count"] == 0
    ).fillna(False)


    # 10. Identificar registros aptos para
    # análisis básicos de duración y distancia.
    df["valid_duration_distance"] = (
        (df["trip_duration_minutes"] > 0)
        & (df["trip_distance"] > 0)
    )

    print("Variables analíticas generadas correctamente.")

    return df

def renombrar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Traduce los nombres de las columnas del DataFrame final a español.
    """
    traduccion_columnas = {
        # Columnas originales
        "VendorID": "id_proveedor",
        "tpep_pickup_datetime": "fecha_hora_inicio",
        "tpep_dropoff_datetime": "fecha_hora_termino",
        "passenger_count": "cantidad_pasajeros",
        "trip_distance": "distancia_viaje",
        "RatecodeID": "id_tarifa",
        "store_and_fwd_flag": "indicador_almacenado_enviado",
        "PULocationID": "id_ubicacion_origen",
        "DOLocationID": "id_ubicacion_destino",
        "payment_type": "tipo_pago",
        "fare_amount": "monto_tarifa",
        "extra": "cargo_extra",
        "mta_tax": "impuesto_mta",
        "tip_amount": "monto_propina",
        "tolls_amount": "monto_peajes",
        "improvement_surcharge": "recargo_mejora",
        "total_amount": "monto_total",
        "congestion_surcharge": "recargo_congestion",
        "Airport_fee": "tarifa_aeropuerto",
        "cbd_congestion_fee": "tarifa_congestion_cbd",
        
        # Columnas creadas en enriquecer_datos
        "trip_duration_minutes": "duracion_viaje_minutos",
        "pickup_date": "fecha_inicio",
        "pickup_hour": "hora_inicio",
        "pickup_day_of_week": "dia_semana_inicio",
        "is_zero_duration": "es_duracion_cero",
        "is_zero_distance": "es_distancia_cero",
        "has_negative_amount": "tiene_monto_negativo",
        "is_passenger_unknown": "es_pasajero_desconocido",
        "is_zero_passengers": "es_cero_pasajeros",
        "valid_duration_distance": "duracion_distancia_valida"
    }

    df = df.rename(columns=traduccion_columnas)
    print("Columnas renombradas a español correctamente.")
    return df


def transformar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Coordina todas las etapas de transformación.
    """

    print("\n[1/5] Validando datos...")
    validar_datos(df)

    print("\n[2/5] Diagnosticando calidad...")
    diagnosticar_datos(df)

    print("\n[3/5] Limpiando datos...")
    df = limpiar_datos(df)

    print("\n[4/5] Enriqueciendo datos...")
    df = enriquecer_datos(df)

    print("\n[5/5] Renombrando columnas a español...")
    df = renombrar_columnas(df)

    print("\n========== TRANSFORMACIÓN FINALIZADA ==========")
    print(f"Registros finales: {len(df)}")
    print(f"Columnas finales: {len(df.columns)}")

    return df


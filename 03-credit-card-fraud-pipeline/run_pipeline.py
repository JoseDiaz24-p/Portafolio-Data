import logging
import os
import sys
import time

from src.extract import extraer_datos
from src.transform import transformar_datos
from src.load import cargar_datos
from src.analytics import analizar_datos


# ==========================================
# CONFIGURACIÓN DEL LOGGING
# ==========================================

logging.basicConfig(
    level=logging.INFO,

    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(message)s"
    ),

    stream=sys.stdout
)

logger = logging.getLogger(__name__)


# ==========================================
# FUNCIÓN PRINCIPAL DEL PIPELINE
# ==========================================

def main() -> int:
    """
    Ejecuta el pipeline completo de análisis
    de transacciones de tarjetas de crédito.

    Etapas:
        1. Extracción.
        2. Transformación.
        3. Carga.
        4. Análisis.

    Retorna:
        0: Ejecución exitosa.
        1: Error durante la ejecución.
    """

    inicio_pipeline = time.perf_counter()

    etapa_actual = "Configuración"

    try:

        # ==========================================
        # CONFIGURACIÓN DEL ALMACENAMIENTO
        # ==========================================

        modo = os.getenv(
            "LOAD_MODE",
            "local"
        ).strip().lower()

        if modo not in ("local", "s3"):

            raise ValueError(
                f"Modo de almacenamiento inválido: {modo}"
            )

        logger.info(
            "Iniciando pipeline Credit Card Fraud."
        )

        logger.info(
            "Modo de almacenamiento: %s",
            modo
        )


        # ==========================================
        # 1. EXTRACCIÓN DE DATOS
        # ==========================================

        etapa_actual = "Extracción"

        logger.info(
            "[1/4] Extrayendo datos..."
        )

        inicio_extract = time.perf_counter()

        df = extraer_datos()

        logger.info(
            "Registros extraídos: %s",
            f"{len(df):,}"
        )

        logger.info(
            "Columnas extraídas: %s",
            len(df.columns)
        )

        logger.info(
            "Tiempo de extracción: %.2f segundos",
            time.perf_counter() - inicio_extract
        )


        # ==========================================
        # 2. TRANSFORMACIÓN DE DATOS
        # ==========================================

        etapa_actual = "Transformación"

        logger.info(
            "[2/4] Transformando datos..."
        )

        inicio_transform = time.perf_counter()

        df = transformar_datos(df)

        logger.info(
            "Registros transformados: %s",
            f"{len(df):,}"
        )

        logger.info(
            "Columnas finales: %s",
            len(df.columns)
        )

        logger.info(
            "Tiempo de transformación: %.2f segundos",
            time.perf_counter() - inicio_transform
        )


        # ==========================================
        # 3. CARGA DE DATOS
        # ==========================================

        etapa_actual = "Carga"

        logger.info(
            "[3/4] Cargando datos..."
        )

        inicio_load = time.perf_counter()

        destino = cargar_datos(df)

        logger.info(
            "Datos almacenados en: %s",
            destino
        )

        logger.info(
            "Tiempo de carga: %.2f segundos",
            time.perf_counter() - inicio_load
        )

        # El DataFrame ya no es necesario.
        # Las consultas se realizarán sobre el Parquet.
        del df


        # ==========================================
        # 4. ANÁLISIS DE DATOS
        # ==========================================

        etapa_actual = "Análisis"

        logger.info(
            "[4/4] Analizando datos..."
        )

        inicio_analytics = time.perf_counter()

        resultados = analizar_datos(destino)

        logger.info(
            "Consultas analíticas ejecutadas: %s",
            len(resultados)
        )

        logger.info(
            "Tiempo de análisis: %.2f segundos",
            time.perf_counter() - inicio_analytics
        )


        # ==========================================
        # FINALIZACIÓN DEL PIPELINE
        # ==========================================

        tiempo_total = (
            time.perf_counter() - inicio_pipeline
        )

        logger.info(
            "Pipeline finalizado correctamente."
        )

        logger.info(
            "Tiempo total: %.2f segundos",
            tiempo_total
        )

        return 0


    except Exception:

        # Registrar la etapa que produjo el error
        # junto con el traceback correspondiente.

        logger.exception(
            "El pipeline falló durante la etapa: %s",
            etapa_actual
        )

        logger.error(
            "Tiempo transcurrido: %.2f segundos",
            time.perf_counter() - inicio_pipeline
        )

        return 1


# ==========================================
# PUNTO DE ENTRADA
# ==========================================

if __name__ == "__main__":

    raise SystemExit(main())
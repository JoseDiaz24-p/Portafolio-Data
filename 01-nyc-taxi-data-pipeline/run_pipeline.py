import logging
import time

from src.extract import extraer_datos
from src.transform import transformar_datos
from src.load import cargar_datos
from src.analytics import analizar_datos


# Configuración básica del sistema de logging.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def main():
    """
    Ejecuta y coordina todas las etapas
    del pipeline de datos NYC Taxi.
    """

    # Registrar el tiempo de inicio.
    inicio_pipeline = time.perf_counter()

    logger.info("Iniciando pipeline NYC Taxi.")

    try:

        # =====================================
        # 1. EXTRACCIÓN
        # =====================================

        logger.info("[1/4] Extrayendo datos...")

        inicio_etapa = time.perf_counter()

        df = extraer_datos()

        logger.info(
            "Registros extraídos: %s",
            f"{len(df):,}"
        )

        logger.info(
            "Tiempo de extracción: %.2f segundos",
            time.perf_counter() - inicio_etapa
        )


        # =====================================
        # 2. TRANSFORMACIÓN
        # =====================================

        logger.info("[2/4] Transformando datos...")

        inicio_etapa = time.perf_counter()

        df = transformar_datos(df)

        logger.info(
            "Registros transformados: %s",
            f"{len(df):,}"
        )

        logger.info(
            "Tiempo de transformación: %.2f segundos",
            time.perf_counter() - inicio_etapa
        )


        # =====================================
        # 3. CARGA
        # =====================================

        logger.info("[3/4] Cargando datos...")

        inicio_etapa = time.perf_counter()

        # El archivo load.py selecciona el destino
        # según la modalidad de almacenamiento.
        ruta = cargar_datos(df)

        logger.info("Datos almacenados en: %s", ruta)

        logger.info(
            "Tiempo de carga: %.2f segundos",
            time.perf_counter() - inicio_etapa
        )

        # Liberar la referencia al DataFrame,
        # porque analytics consulta directamente el Parquet.
        del df


        # =====================================
        # 4. ANÁLISIS
        # =====================================

        logger.info("[4/4] Analizando datos...")

        inicio_etapa = time.perf_counter()

        # Utilizar la ruta devuelta por load.py.
        resultados = analizar_datos(ruta)

        logger.info(
            "Consultas analíticas ejecutadas: %s",
            len(resultados)
        )

        logger.info(
            "Tiempo de análisis: %.2f segundos",
            time.perf_counter() - inicio_etapa
        )


        # =====================================
        # FINALIZACIÓN DEL PIPELINE
        # =====================================

        tiempo_total = (
            time.perf_counter() - inicio_pipeline
        )

        logger.info("Pipeline finalizado correctamente.")

        logger.info(
            "Tiempo total: %.2f segundos",
            tiempo_total
        )

        return 0

    except Exception:

        # Registrar el error y finalizar
        # sin ejecutar las etapas restantes.
        logger.exception(
            "El pipeline falló durante su ejecución."
        )

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
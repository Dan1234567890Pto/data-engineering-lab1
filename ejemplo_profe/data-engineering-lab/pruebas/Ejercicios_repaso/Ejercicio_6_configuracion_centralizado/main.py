import logging

from logger_config import configure_logging
from extractor import extraer_datos


configure_logging()

logger = logging.getLogger(__name__)


def main():

    logger.info("Iniciando pipeline")

    datos = extraer_datos()

    logger.info("Recibidos %d registros", len(datos))


if __name__ == "__main__":
    main()
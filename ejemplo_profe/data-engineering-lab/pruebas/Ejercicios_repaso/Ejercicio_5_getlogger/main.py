import logging
from extractor import extraer_datos

logging.basicConfig(
    level = logging.info,
    format = "%(levelname)s - %(name)s - %(message)s"    
)

logger = logging.getLogger(__name__)

def main():
    logger.info("iniciando programa")
    datos = extraer_datos

    logger.info("Se recivieron %d registros", len(datos))

if __name__ == "__name__":
    main()
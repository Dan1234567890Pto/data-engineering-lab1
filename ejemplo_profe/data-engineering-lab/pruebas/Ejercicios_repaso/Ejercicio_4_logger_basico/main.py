"""
DEJAMOS EL RPINT Y COMENZAMOS CON LOGGIN

import logging

logging.basicConfig(
    level = logging.info,
    format = "%(levelname)s - %(message)s"
)

logging.info("programa iniciado")
logging.warning("Esto es una advertencia")
logging.erro("Ocurrió un error")


DEBUG -
INFO - 
WARNING -
CRITICAL -

"""

import logging

logging.basicConfig(
    level = logging.DEBUG,
    format = "%(levelname)s - %(message)s"
)

logging.debug("Mensaje de debug")
logging.info("programa iniciado")
logging.warning("Esto es una advertencia")
logging.erro("Ocurrió un error")
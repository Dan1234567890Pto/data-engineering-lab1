"""
Configuración centralizada del sistema de logging.
"""

import logging
from pathlib import Path


def setup_logging(project_root: Path) -> None:
    """Configura la salida de logs a archivo (logs/pipeline.log) y consola."""
    log_directory = project_root / "logs"
    log_directory.mkdir(parents=True, exist_ok=True)
    log_file = log_directory / "pipeline.log"

    formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Evitar handlers duplicados si se llama más de una vez
    if root_logger.handlers:
        root_logger.handlers.clear()

    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
"""
Extractor genérico para archivos CSV (valores separados por comas).

Responsabilidades:
1. Verificar que el archivo exista y sea un archivo regular.
2. Abrir el archivo con codificación utf-8-sig.
3. Leer encabezados y validar estrictamente el contrato estructural.
4. Leer registros mediante csv.DictReader.
5. Regresar list[dict[str, str]].
"""

import csv
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def validate_file(file_path: Path) -> None:
    """
    Valida que la ruta exista y corresponda a un archivo regular.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"No existe el archivo: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"La ruta no corresponde a un archivo: {file_path}")


def validate_columns(
    actual_columns: list[str],
    required_columns: list[str],
) -> None:
    """
    Valida estrictamente que no falten, sobren ni se repitan columnas.
    """
    missing_columns: list[str] = []
    unexpected_columns: list[str] = []
    duplicate_columns: list[str] = []

    for column in required_columns:
        if column not in actual_columns:
            missing_columns.append(column)

    for column in actual_columns:
        if column not in required_columns:
            unexpected_columns.append(column)

    for column in actual_columns:
        if actual_columns.count(column) > 1 and column not in duplicate_columns:
            duplicate_columns.append(column)

    if missing_columns or unexpected_columns or duplicate_columns:
        message = "El archivo no cumple con el contrato estructural"
        if missing_columns:
            message += f" | Columnas faltantes: {missing_columns}"
        if unexpected_columns:
            message += f" | Columnas inesperadas: {unexpected_columns}"
        if duplicate_columns:
            message += f" | Columnas duplicadas: {duplicate_columns}"
        raise ValueError(message)


def extract_csv(
    file_path: Path,
    required_columns: list[str],
) -> list[dict[str, str]]:
    """
    Extrae registros después de validar la estructura del CSV.
    """
    logger.info("Iniciando extracción del archivo: %s", file_path.name)
    validate_file(file_path)

    with open(
        file_path,
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            raise ValueError(f"El archivo CSV no contiene encabezados: {file_path.name}")

        actual_columns = [column.strip() for column in reader.fieldnames]
        validate_columns(actual_columns, required_columns)
        logger.info("Contrato estructural validado correctamente para: %s", file_path.name)

        # Normalizar llaves del diccionario por si algún encabezado tenía espacios externos
        reader.fieldnames = actual_columns
        records = list(reader)

        if not records:
            logger.warning("El archivo %s tiene encabezados válidos pero 0 registros.", file_path.name)
        else:
            logger.info("Registros extraídos de %s: %s", file_path.name, len(records))

        return records
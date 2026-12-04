"""
Extractor Generico de Archivos CSV (Comma Separated Values)
...
"""

import csv
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

#===================== Funcion que valida la existencia del archivo y que sea un archivo ================

def validate_file(file_path: Path) -> None:
    """
    Valida que la ruta exista y sea un archivo
    """
    if not file_path.exists():
        raise FileNotFoundError(f"No existe el archivo: {file_path}") # Corregido "archivoÑ"

    if not file_path.is_file():
        raise ValueError(f"La ruta no corresponde a un archivo: {file_path}")


#======================= Funcion que valida las columnas del CSV =========================

# Esta función debe ir a nivel del módulo, sin indentar dentro de validate_file
def validate_columns(
    actual_columns: list[str],
    required_columns: list[str]
) -> None:
    """
    Valida estrictamente la estructura del archivo
    """
    actual_set = set(actual_columns)
    required_set = set(required_columns)

    missing_columns = required_set - actual_set

    seen_columns: set[str] = set()
    duplicated_columns: set[str] = set()

    for column in actual_columns:
        if column in seen_columns:
            duplicated_columns.add(column)
        else:
            seen_columns.add(column)

    if missing_columns or duplicated_columns:
        message = "El archivo CSV no cumple con el contrato estructural"

        if missing_columns:
            message += f"\nColumnas faltantes: {sorted(missing_columns)}"

        if duplicated_columns:
            message += f"\nColumnas duplicadas: {sorted(duplicated_columns)}"

        raise ValueError(message)



def extract_csv(
        file_path: Path, 
        required_columns: list[str]
) -> list[dict[str, str]]:
    """
    Extrae registros despues de validar la estructura del CSV
    """
    logger.info("Iniciando extraccion del archivo: %s", file_path.name)

    validate_file(file_path)

    logger.info("Archivo localizado correctamente: %s", file_path)

    with open(
        file_path,
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as csv_file:

        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            raise ValueError("El archivo CSV no contiene encabezados")

        actual_columns: list[str] = []

        for column in reader.fieldnames:
            actual_columns.append(column.strip())

        # Ahora validate_columns está al alcance correcto para ser llamada aquí
        validate_columns(actual_columns, required_columns)

        reader.fieldnames = actual_columns

        logger.info("Contrato estructural validado correctamente")

        records = []
        for row_number, row in enumerate(reader, start=2):
            row["source_raw_number"] = row_number
            records.append(row)

        logger.info("Registros extraidos: %s", len(records))

        return records
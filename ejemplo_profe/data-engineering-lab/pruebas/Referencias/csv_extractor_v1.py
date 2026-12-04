"""
Extractor generico para archivos CSV (valores separados por comas)

Responsabilidades:
1. Verificar que el archivo exista
2. Abirlo
3. leer encabezados
4. validar el contrato
5. leer registros
6. regresar list[dict]

No realiza todavia:

- Conversion de tipos 
- validacion de fechas
- tratamiento de nulos
- reglas del negocio
- Eliminacion de duplicados

"""
import csv
import logging
from pathlib import Path #importamos el path porque el extrator no construye la ruta del proyecto, pero si recibe
# un objeto path


logger = logging.getLogger(__name__)
#===========================================================================
# funcion que valida la existencia de un archivo que sea un archivo
#===========================================================================
def validate_file (file_path: Path) -> None:
    """
    Valida que el ruta exista y sea un archivo CSV
    """
    # file_path -> esta en el paquete pathlib y verifica si el archivo existe  
    if not file_path.exists():
        raise FileNotFoundError(
            f"no existe el archivo: {file_path}"
        )
    # is_file() -> esta en el paquete pathlib y verifica que el csv sea un archivo no una carpeta
    if not file_path.is_file():
        raise ValueError(
            f"La ruta no corresponde a un archivo: {file_path}"
        )
    # raise genera una exepcion y detiene el flujo normal

#===========================================================================
# funcion que valida las columnas
#===========================================================================
def validate_colummns(
    actual_columns: list[str],
    required_columns: list[str],
) -> None:
    """
    Valida estrictamente la estuctura del archivo
    """
    missing_columns = [],
    unexpected_columns = [],
    duplicate_columns = [],
# este ciclo verifica si no faltan columnas, si faltan entonces las guarda en la lista missing_columns, si le falta
    for column in required_columns:
        if column not in actual_columns:
            missing_columns.append(column)
# este ciclo verifica si hay columnas inesperadas, si hay entonces las guarda en la lista unexpected_columns, si le sobra
    for column in actual_columns:
        if column not in required_columns:
            unexpected_columns.append(column)
# este ciclo verifica si hay columnas duplicadas, si hay entonces las guarda en la lista duplicate_columns
    for column in actual_columns:
        if actual_columns.count(column) > 1:
            if column not in duplicate_columns:
                duplicate_columns.append(column)
    if missing_columns or unexpected_columns or duplicate_columns:
        message = "El archivo no cumple con el contrato estructural"
        if missing_columns:
            message += f"\ncolumnas faltantes: {missing_columns}"
        if unexpected_columns:
            message += f"\ncolumnas inesperadas: {unexpected_columns}"
        if duplicate_columns:
            message += f"\ncolumnas duplicadas: {duplicate_columns}"
        raise ValueError(message)

def extract_csv(
    file_path: Path,
    required_columns: list[str],
) -> list[dict[str,str]]:
    """
    Extrae registros despues de validar
    la estructura del csv
    """
    logger.info("iniciando la extraccion de datos del archivo %s", file_path.name)
    validate_file(file_path)

    logger.info("Archivo localizado correctamente: %s", file_path)
    with open (
        file_path,
        mode="r",
        encoding="utf-8-sig",
        newline="",
    )as csv_file:

        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise ValueError("El archivo CSV no contiene encabezados")
        actual_columns = []
        for column in reader.fieldnames:
            actual_columns.append(
                column.strip()
            )
        validate_columns(
            actual_columns,
            required_columns
        )
        logger.info("Contrato estructural validado correctamente")
        records = list(reader)
        logger.info("Registros extraídos: %s", len(records))
        return records


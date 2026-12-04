"""
Punto de entrada principal del pipeline
"""

import logging
from pathlib import Path
import pandas as pd

from src.config.logging_config import setup_logging
from src.contracts.ventas_contract import REQUIRED_COLUMNS
from src.extract.csv_extractor import extract_csv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# VENTAS_FILE = PROJECT_ROOT / "data" / "incoming" / "ventas.csv"
VENTAS_FILE = PROJECT_ROOT / "data" / "test_cases" / "ventas_cantidad_invalida.csv"

logger = logging.getLogger(__name__)

def main () -> None:

    """
    Ejecuta la extracción del archivo ventas
    """

    setup_logging()

    logger.info("Inicio del pipeline")

    try:
        records = extract_csv (
            file_path=VENTAS_FILE,
            required_columns=REQUIRED_COLUMNS
        )

        logger.info("Extracción Finalizada Correctamente")

        if records:
            df_ventas = pd.DataFrame(records)
            # print('\nPrimeras filas del DataFrame:')
            # print(df_ventas.head())

            # # Inspeccionar el DataFrame
            # # dtypes: es el atributo
            # print(df_ventas.dtypes)
            
            # # info() es un método que imprime numero de filas, columna, valores reconocidos como nulos y memoria estimada; no requiere un print
            # print('================================ Método info() ================================')
            # df_ventas.info()

            # # Columns -> lista de etiquetas de columnas
            # print('================================ Columns ================================')
            # print (df_ventas.columns)

            # # Experimentar como realizar una conversión numérica sin modificar la columna

            # cantidades_numericas=pd.to_numeric(df_ventas['cantidad'], errors="coerce")

            # print(cantidades_numericas.head())

            # print("Tipo de dato de la cantidad: ", cantidades_numericas.dtype)

            # # Asignación al DataFrame

            # # Al ejecutar el pd.to_numeric el comportamiento predeterminado es error = "raise"
            # # error="coerce" convierte texto imposible ("abc") en un valor faltante ('NAN') en lugar de lanzar el error

            df_ventas["cantidad"] = pd.to_numeric(
                df_ventas["cantidad"], errors="coerce"
            )

            # print(df_ventas["cantidad"].head())
            # print(df_ventas.dtypes)

            # # Detectar, contar y filtrar nulos

            # print(df_ventas["cantidad"].isna())
            # print(df_ventas["cantidad"].isna().sum())

            # registros_con_cantidad_nula = (
            #     df_ventas.loc[df_ventas["cantidad"].isna()]
            # )
            # print(registros_con_cantidad_nula)

            # registros_sin_cantidad_nula = df_ventas.loc[df_ventas["cantidad"].notna()]
            # print(registros_sin_cantidad_nula)

            # print("Tamaño del dataframe: ", registros_sin_cantidad_nula.shape)
            # print("Numero de filas del dataframe: ", len(registros_con_cantidad_nula))

            # registros_con_cantidad_nula2 = (
            #                 df_ventas.loc[~df_ventas["cantidad"].isna()]
            #             )
            # print(registros_con_cantidad_nula2)

            # # Conservar el valor original
            # # Copiar una columna del Dataframe

            df_ventas["cantidad_original"] = df_ventas["cantidad"].copy()
            # print("=============== Dataframe con el valor original ===============")
            # print(df_ventas[["venta_id", "cantidad_original", "cantidad"]].head())

            # # Distinguir una cadena vacía de texto no numérico
            # print("=============== Distinguir entre una cadena vacia de texto no numerico ===============")
            # cantidad_vacia = df_ventas["cantidad_original"] == ""
            # print(cantidad_vacia)

            # cantidad_nulas = df_ventas["cantidad"].isna()
            # print(cantidad_nulas)

            # cantidad_no_numerica = (
            #     cantidad_nulas & ~cantidad_vacia
            # )
            # print(cantidad_no_numerica)
            cantidad_no_positiva = df_ventas["cantidad"] <= 0 
            print(df_ventas.loc[cantidad_no_positiva])

            

        else:
            logger.warning("El archivo fue extraido correctamente, pero no contiene registros")

    except FileNotFoundError as error:
        logger.error(
            "Error de archivo: %s",
            error
        )

    except ValueError as error:
        logger.error(
            "Error de estrucura: %s",
            error
        )

    finally:
        logger.info("Fin de la ejecución")

if __name__ == "__main__":
    main()

"""
Orquestador principal del pipeline de preparación CSV (Actividad 2 - Caso 16: Motor Repuestos).
Ejecución desde la raíz del proyecto:
    python -m src.main
"""

import logging
from pathlib import Path
import pandas as pd

from src.config.logging_config import setup_logging
from src.extract.csv_extractor import extract_csv
from src.contracts.clientes_contract import REQUIRED_COLUMNS as CLIENTES_COLS
from src.contracts.productos_contract import REQUIRED_COLUMNS as PRODUCTOS_COLS
from src.contracts.campanas_contract import REQUIRED_COLUMNS as CAMPANAS_COLS
from src.contracts.operaciones_contract import REQUIRED_COLUMNS as OPERACIONES_COLS
from src.contracts.trafico_web_contract import REQUIRED_COLUMNS as TRAFICO_COLS
from src.transform.csv_quality import (
    get_extraction_timestamp,
    add_source_metadata,
    validate_clientes,
    validate_productos,
    validate_campanas,
    validate_operaciones,
    validate_trafico_web,
)

logger = logging.getLogger(__name__)


def export_dataset(df: pd.DataFrame, output_path: Path) -> None:
    """Exporta un DataFrame a CSV con utf-8-sig, coma, punto decimal y sin índice."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
        sep=",",
        decimal=".",
    )


def process_catalog_source(
    source_name: str,
    incoming_dir: Path,
    processed_dir: Path,
    rejected_dir: Path,
    required_cols: list[str],
    validator_fn,
    valid_filename: str,
    rejected_filename: str,
    extracted_at: str,
    quality_rows: list[dict],
) -> pd.DataFrame | None:
    """Extrae, valida, concilia y exporta una fuente de catálogo (clientes, productos, campañas)."""
    file_path = incoming_dir / source_name

    try:
        raw_records = extract_csv(file_path, required_cols)
    except (FileNotFoundError, ValueError) as exc:
        logger.error("Fallo estructural en %s: %s", source_name, exc)
        quality_rows.append(
            {
                "archivo": source_name,
                "regla": "Contrato estructural y lectura",
                "filas_revisadas": 0,
                "incidencias": 1,
                "resultado": f"FALLO_ESTRUCTURAL: {exc}",
            }
        )
        return None

    enriched = add_source_metadata(raw_records, source_name, extracted_at)
    df_valid, df_rejected, rules_summary = validator_fn(enriched, required_cols)

    extracted_count = len(enriched)
    valid_count = len(df_valid)
    rejected_count = len(df_rejected)

    if extracted_count != (valid_count + rejected_count):
        raise RuntimeError(
            f"Error de conciliación en {source_name}: "
            f"extraídos={extracted_count}, válidos={valid_count}, rechazados={rejected_count}"
        )

    export_dataset(df_valid, processed_dir / valid_filename)
    export_dataset(df_rejected, rejected_dir / rejected_filename)

    logger.info(
        "Conciliación %s -> extraídos: %s | válidos: %s | rechazados: %s",
        source_name,
        extracted_count,
        valid_count,
        rejected_count,
    )

    if rejected_count > 0:
        logger.warning(
            "Motivos de rechazo en %s: %s",
            source_name,
            df_rejected["_rejection_reason"].value_counts().to_dict(),
        )

    quality_rows.append(
        {
            "archivo": source_name,
            "regla": "Contrato estructural y lectura",
            "filas_revisadas": extracted_count,
            "incidencias": 0,
            "resultado": "OK",
        }
    )
    for item in rules_summary:
        quality_rows.append(
            {
                "archivo": source_name,
                "regla": item["regla"],
                "filas_revisadas": extracted_count,
                "incidencias": item["incidencias"],
                "resultado": "OK" if item["incidencias"] == 0 else "CON_INCIDENCIAS",
            }
        )

    return df_valid


def run_pipeline(
    incoming_dir: Path | None = None,
    processed_dir: Path | None = None,
    rejected_dir: Path | None = None,
    docs_dir: Path | None = None,
) -> None:
    """Ejecuta el pipeline completo de extracción, metadatos, calidad y exportación."""
    project_root = Path(__file__).resolve().parent.parent
    setup_logging(project_root)

    incoming_dir = incoming_dir or (project_root / "data" / "incoming")
    processed_dir = processed_dir or (project_root / "data" / "processed")
    rejected_dir = rejected_dir or (project_root / "data" / "rejected")
    docs_dir = docs_dir or (project_root / "docs")

    extracted_at = get_extraction_timestamp()
    quality_rows: list[dict] = []

    logger.info("=== INICIO PIPELINE PREPARACIÓN CSV - CASO 16 MOTOR REPUESTOS ===")
    logger.info("Marca temporal UTC de ejecución: %s", extracted_at)

    # 1. Validar catálogos primero (Regla 6)
    df_clientes_valid = process_catalog_source(
        source_name="clientes_sql_export.csv",
        incoming_dir=incoming_dir,
        processed_dir=processed_dir,
        rejected_dir=rejected_dir,
        required_cols=CLIENTES_COLS,
        validator_fn=validate_clientes,
        valid_filename="clientes_validos.csv",
        rejected_filename="clientes_rechazados.csv",
        extracted_at=extracted_at,
        quality_rows=quality_rows,
    )

    df_productos_valid = process_catalog_source(
        source_name="productos_sql_export.csv",
        incoming_dir=incoming_dir,
        processed_dir=processed_dir,
        rejected_dir=rejected_dir,
        required_cols=PRODUCTOS_COLS,
        validator_fn=validate_productos,
        valid_filename="productos_validos.csv",
        rejected_filename="productos_rechazados.csv",
        extracted_at=extracted_at,
        quality_rows=quality_rows,
    )

    df_campanas_valid = process_catalog_source(
        source_name="campanas.csv",
        incoming_dir=incoming_dir,
        processed_dir=processed_dir,
        rejected_dir=rejected_dir,
        required_cols=CAMPANAS_COLS,
        validator_fn=validate_campanas,
        valid_filename="campanas_validas.csv",
        rejected_filename="campanas_rechazadas.csv",
        extracted_at=extracted_at,
        quality_rows=quality_rows,
    )

    # Catálogos de respaldo vacíos si alguno falló estructuralmente
    clientes_ref = (
        df_clientes_valid
        if df_clientes_valid is not None
        else pd.DataFrame(columns=CLIENTES_COLS)
    )
    productos_ref = (
        df_productos_valid
        if df_productos_valid is not None
        else pd.DataFrame(columns=PRODUCTOS_COLS)
    )
    campanas_ref = (
        df_campanas_valid
        if df_campanas_valid is not None
        else pd.DataFrame(columns=CAMPANAS_COLS)
    )

    # 2. Validar Operaciones (con referencias a clientes, productos y campañas)
    op_file = "operaciones_sql_export.csv"
    try:
        op_records = extract_csv(incoming_dir / op_file, OPERACIONES_COLS)
        op_enriched = add_source_metadata(op_records, op_file, extracted_at)
        df_op_valid, df_op_rejected, op_rules = validate_operaciones(
            op_enriched,
            OPERACIONES_COLS,
            clientes_ref,
            productos_ref,
            campanas_ref,
        )
        if len(op_enriched) != (len(df_op_valid) + len(df_op_rejected)):
            raise RuntimeError(f"Error de conciliación en {op_file}")

        export_dataset(df_op_valid, processed_dir / "operaciones_validas.csv")
        export_dataset(df_op_rejected, rejected_dir / "operaciones_rechazadas.csv")

        logger.info(
            "Conciliación %s -> extraídos: %s | válidos: %s | rechazados: %s",
            op_file,
            len(op_enriched),
            len(df_op_valid),
            len(df_op_rejected),
        )
        if len(df_op_rejected) > 0:
            logger.warning(
                "Motivos de rechazo en %s: %s",
                op_file,
                df_op_rejected["_rejection_reason"].value_counts().to_dict(),
            )

        quality_rows.append(
            {
                "archivo": op_file,
                "regla": "Contrato estructural y lectura",
                "filas_revisadas": len(op_enriched),
                "incidencias": 0,
                "resultado": "OK",
            }
        )
        for item in op_rules:
            quality_rows.append(
                {
                    "archivo": op_file,
                    "regla": item["regla"],
                    "filas_revisadas": len(op_enriched),
                    "incidencias": item["incidencias"],
                    "resultado": "OK" if item["incidencias"] == 0 else "CON_INCIDENCIAS",
                }
            )
    except (FileNotFoundError, ValueError) as exc:
        logger.error("Fallo estructural en %s: %s", op_file, exc)
        quality_rows.append(
            {
                "archivo": op_file,
                "regla": "Contrato estructural y lectura",
                "filas_revisadas": 0,
                "incidencias": 1,
                "resultado": f"FALLO_ESTRUCTURAL: {exc}",
            }
        )

    # 3. Validar Tráfico Web (con referencia a campañas)
    tw_file = "trafico_web.csv"
    try:
        tw_records = extract_csv(incoming_dir / tw_file, TRAFICO_COLS)
        tw_enriched = add_source_metadata(tw_records, tw_file, extracted_at)
        df_tw_valid, df_tw_rejected, tw_rules = validate_trafico_web(
            tw_enriched,
            TRAFICO_COLS,
            campanas_ref,
        )
        if len(tw_enriched) != (len(df_tw_valid) + len(df_tw_rejected)):
            raise RuntimeError(f"Error de conciliación en {tw_file}")

        export_dataset(df_tw_valid, processed_dir / "trafico_web_valido.csv")
        export_dataset(df_tw_rejected, rejected_dir / "trafico_web_rechazado.csv")

        logger.info(
            "Conciliación %s -> extraídos: %s | válidos: %s | rechazados: %s",
            tw_file,
            len(tw_enriched),
            len(df_tw_valid),
            len(df_tw_rejected),
        )
        if len(df_tw_rejected) > 0:
            logger.warning(
                "Motivos de rechazo en %s: %s",
                tw_file,
                df_tw_rejected["_rejection_reason"].value_counts().to_dict(),
            )

        quality_rows.append(
            {
                "archivo": tw_file,
                "regla": "Contrato estructural y lectura",
                "filas_revisadas": len(tw_enriched),
                "incidencias": 0,
                "resultado": "OK",
            }
        )
        for item in tw_rules:
            quality_rows.append(
                {
                    "archivo": tw_file,
                    "regla": item["regla"],
                    "filas_revisadas": len(tw_enriched),
                    "incidencias": item["incidencias"],
                    "resultado": "OK" if item["incidencias"] == 0 else "CON_INCIDENCIAS",
                }
            )
    except (FileNotFoundError, ValueError) as exc:
        logger.error("Fallo estructural en %s: %s", tw_file, exc)
        quality_rows.append(
            {
                "archivo": tw_file,
                "regla": "Contrato estructural y lectura",
                "filas_revisadas": 0,
                "incidencias": 1,
                "resultado": f"FALLO_ESTRUCTURAL: {exc}",
            }
        )

    # 4. Exportar reporte de control de calidad
    df_quality = pd.DataFrame(
        quality_rows,
        columns=["archivo", "regla", "filas_revisadas", "incidencias", "resultado"],
    )
    export_dataset(df_quality, docs_dir / "control_calidad.csv")
    logger.info("Reporte de calidad guardado en: %s", docs_dir / "control_calidad.csv")
    logger.info("=== FIN PIPELINE PREPARACIÓN CSV ===")


if __name__ == "__main__":
    run_pipeline()
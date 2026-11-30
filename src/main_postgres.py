"""
Orquestador DE-06: Carga y persistencia en PostgreSQL para Caso 16: Motor Repuestos.
Uso:
    python -m src.main_postgres --modo FULL
    python -m src.main_postgres --modo APPEND
"""

import argparse
import hashlib
import logging
from pathlib import Path

from src.config.logging_config import setup_logging
from src.contracts import (
    campanas_contract,
    clientes_contract,
    operaciones_contract,
    productos_contract,
    trafico_web_contract,
)
from src.db.postgres_conn import conectar_postgres
from src.extract.csv_extractor import extract_csv
from src.load.postgres_loader import (
    cargar_aptos,
    cargar_problemas,
    limpiar_tablas_motor_repuestos,
)
from src.transform.motor_repuestos_quality import (
    aplicar_politica_calidad,
    construir_vista_investigacion,
    diagnosticar_calidad_detallada,
    preparar_aptos,
    separar_por_estado,
    transform_entidad,
)

logger = logging.getLogger(__name__)

FUENTES_ORDEN = [
    ("clientes", "clientes_sql_export.csv", clientes_contract.REQUIRED_COLUMNS),
    ("productos", "productos_sql_export.csv", productos_contract.REQUIRED_COLUMNS),
    ("campanas", "campanas.csv", campanas_contract.REQUIRED_COLUMNS),
    ("operaciones", "operaciones_sql_export.csv", operaciones_contract.REQUIRED_COLUMNS),
    ("trafico_web", "trafico_web.csv", trafico_web_contract.REQUIRED_COLUMNS),
]


def main(modo_carga: str) -> None:
    project_root = Path(__file__).resolve().parents[1]
    setup_logging(project_root)

    modo = modo_carga.strip().upper()
    if modo not in {"FULL", "APPEND"}:
        raise ValueError(f"Modo inválido: {modo_carga}. Use FULL o APPEND.")

    incoming_dir = project_root / "data" / "incoming"
    logger.info("=== INICIO DE-06 POSTGRESQL (MOTOR REPUESTOS) | modo=%s ===", modo)

    refs_validas: dict[str, set] = {}
    paquetes_carga = []

    # 1. Extracción, SHA-256 y clasificación en 3 estados por cada fuente
    for entidad, filename, required_cols in FUENTES_ORDEN:
        archivo = incoming_dir / filename
        records = extract_csv(file_path=archivo, required_columns=required_cols)
        hash_archivo = hashlib.sha256(archivo.read_bytes()).hexdigest()

        df_tipado = transform_entidad(records, entidad)
        df_diag = diagnosticar_calidad_detallada(df_tipado, entidad, refs=refs_validas)
        df_clasif = aplicar_politica_calidad(df_diag)

        df_aptos = preparar_aptos(df_tipado, df_clasif, entidad)
        df_inv = construir_vista_investigacion(records, df_clasif)
        df_rech, df_rev = separar_por_estado(df_inv)

        if entidad == "clientes" and not df_aptos.empty:
            refs_validas["clientes"] = set(df_aptos["id_cliente"].tolist())
        elif entidad == "productos" and not df_aptos.empty:
            refs_validas["productos"] = set(df_aptos["id_producto"].tolist())
        elif entidad == "campanas" and not df_aptos.empty:
            refs_validas["campanas"] = set(df_aptos["id_campana"].tolist())

        logger.info(
            "[%s] SHA256=%s... | Clasificación -> aptos=%d, rechazados=%d, revisión=%d",
            entidad,
            hash_archivo[:12],
            len(df_aptos),
            len(df_rech),
            len(df_rev),
        )
        paquetes_carga.append((entidad, filename, hash_archivo, df_aptos, df_rech, df_rev))

    # 2. Persistencia transaccional en PostgreSQL (1 sola transacción)
    with conectar_postgres() as conexion:
        if modo == "FULL":
            limpiar_tablas_motor_repuestos(conexion)
            logger.info("Modo FULL: tablas raw.* truncadas.")

        for entidad, filename, hash_archivo, df_aptos, df_rech, df_rev in paquetes_carga:
            apt_ins = cargar_aptos(df_aptos, conexion, entidad, filename, hash_archivo)
            rec_ins = cargar_problemas(df_rech, conexion, entidad, filename, hash_archivo)
            rev_ins = cargar_problemas(df_rev, conexion, entidad, filename, hash_archivo)

            logger.info(
                "[%s] Persistencia (%s) -> aptos: proc=%d/ins=%d/omit=%d | "
                "rechazados: proc=%d/ins=%d/omit=%d | revisión: proc=%d/ins=%d/omit=%d",
                entidad,
                modo,
                len(df_aptos), apt_ins, len(df_aptos) - apt_ins,
                len(df_rech), rec_ins, len(df_rech) - rec_ins,
                len(df_rev), rev_ins, len(df_rev) - rev_ins,
            )

    logger.info("=== FIN DE-06 POSTGRESQL (COMMIT EXITOSO) ===")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DE-06 Carga PostgreSQL Motor Repuestos")
    parser.add_argument("--modo", type=str, default="FULL", help="FULL o APPEND")
    args = parser.parse_args()
    main(modo_carga=args.modo)
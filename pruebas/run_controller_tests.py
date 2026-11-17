"""
Script de pruebas controladas (A, B, C y D) sobre copias temporales.
No modifica los archivos originales de data/incoming/.
Ejecución desde la raíz:
    python pruebas/run_controlled_tests.py
"""

import logging
import shutil
from pathlib import Path
import pandas as pd

from src.main import run_pipeline

logger = logging.getLogger("controlled_tests")


def prepare_temp_env(base_incoming: Path, test_dir: Path) -> tuple[Path, Path, Path, Path]:
    """Crea una copia aislada de data/incoming en una carpeta temporal."""
    if test_dir.exists():
        shutil.rmtree(test_dir)

    inc = test_dir / "incoming"
    proc = test_dir / "processed"
    rej = test_dir / "rejected"
    docs = test_dir / "docs"

    inc.mkdir(parents=True)
    for csv_file in base_incoming.glob("*.csv"):
        shutil.copy2(csv_file, inc / csv_file.name)

    return inc, proc, rej, docs


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    base_incoming = project_root / "data" / "incoming"
    temp_root = project_root / "data" / "temp"

    # ------------------------------------------------------------------
    # PRUEBA A: Contrato estructural (columna faltante, extra, duplicada)
    # ------------------------------------------------------------------
    inc, proc, rej, docs = prepare_temp_env(base_incoming, temp_root / "prueba_a")
    # 1) Columna faltante en clientes (quitamos 'zona')
    df_cli = pd.read_csv(inc / "clientes_sql_export.csv")
    df_cli.drop(columns=["zona"]).to_csv(inc / "clientes_sql_export.csv", index=False)
    # 2) Columna extra en productos
    df_prod = pd.read_csv(inc / "productos_sql_export.csv")
    df_prod["columna_extra"] = "x"
    df_prod.to_csv(inc / "productos_sql_export.csv", index=False)
    # 3) Columna duplicada en campanas (escribimos encabezado repetido manualmente)
    camp_path = inc / "campanas.csv"
    lines = camp_path.read_text(encoding="utf-8-sig").splitlines()
    lines[0] = lines[0] + ",canal"
    lines[1:] = [line + ",redes" for line in lines[1:]]
    camp_path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")

    print("\n================ PRUEBA A: CONTRATO ESTRUCTURAL ================")
    run_pipeline(incoming_dir=inc, processed_dir=proc, rejected_dir=rej, docs_dir=docs)

    # ------------------------------------------------------------------
    # PRUEBA B: Tipos de datos y valores imposibles
    # ------------------------------------------------------------------
    inc, proc, rej, docs = prepare_temp_env(base_incoming, temp_root / "prueba_b")
    df_op = pd.read_csv(inc / "operaciones_sql_export.csv", dtype=str)
    df_op.loc[0, "cantidad"] = "0"              # cantidad <= 0
    df_op.loc[1, "fecha"] = "2026-02-30"        # fecha imposible
    df_op.loc[2, "descuento_pct"] = "1.5"       # descuento > 1
    df_op.loc[3, "precio_unitario"] = "ABC"     # texto en número
    df_op.to_csv(inc / "operaciones_sql_export.csv", index=False)

    df_tw = pd.read_csv(inc / "trafico_web.csv", dtype=str)
    df_tw.loc[0, "sesiones"] = "10"
    df_tw.loc[0, "sesiones_con_compra"] = "15"  # compras > sesiones
    df_tw.to_csv(inc / "trafico_web.csv", index=False)

    print("\n================ PRUEBA B: TIPOS Y VALORES IMPOSIBLES ================")
    run_pipeline(incoming_dir=inc, processed_dir=proc, rejected_dir=rej, docs_dir=docs)

    # ------------------------------------------------------------------
    # PRUEBA C: Referencias rotas e incoherencia entre archivos
    # ------------------------------------------------------------------
    inc, proc, rej, docs = prepare_temp_env(base_incoming, temp_root / "prueba_c")
    df_op = pd.read_csv(inc / "operaciones_sql_export.csv", dtype=str)
    df_op.loc[0, "id_cliente"] = "999999"       # cliente inexistente
    # Venta directa con campaña distinta de SIN_CAMPANA y dispositivo distinto de 'no aplica'
    directo_idx = df_op[df_op["canal"].str.lower() == "directo"].index[0]
    df_op.loc[directo_idx, "dispositivo"] = "mobile"
    df_op.loc[directo_idx, "id_campana"] = "CAMP_INVALIDA"
    # Venta digital con periodo distinto al de la campaña
    digital_idx = df_op[df_op["canal"].str.lower() != "directo"].index[0]
    df_op.loc[digital_idx, "fecha"] = "2025-01-15"
    df_op.to_csv(inc / "operaciones_sql_export.csv", index=False)

    print("\n================ PRUEBA C: REFERENCIAS E INCOHERENCIA ================")
    run_pipeline(incoming_dir=inc, processed_dir=proc, rejected_dir=rej, docs_dir=docs)

    # ------------------------------------------------------------------
    # PRUEBA D: Duplicados exactos vs. duplicados en conflicto
    # ------------------------------------------------------------------
    inc, proc, rej, docs = prepare_temp_env(base_incoming, temp_root / "prueba_d")
    df_cli = pd.read_csv(inc / "clientes_sql_export.csv", dtype=str)
    # 1) Copia exacta de fila 0 (se conserva la primera, se rechaza la copia)
    exact_copy = df_cli.iloc[[0]].copy()
    # 2) Conflicto en fila 1 (mismo id_cliente, distinta zona -> se rechazan ambas)
    conflict_copy = df_cli.iloc[[1]].copy()
    conflict_copy["zona"] = "ZONA_CONFLICTO_TEST"
    df_cli_test = pd.concat([df_cli, exact_copy, conflict_copy], ignore_index=True)
    df_cli_test.to_csv(inc / "clientes_sql_export.csv", index=False)

    print("\n================ PRUEBA D: DUPLICADOS EXACTOS VS CONFLICTO ================")
    run_pipeline(incoming_dir=inc, processed_dir=proc, rejected_dir=rej, docs_dir=docs)

    # Limpiar carpetas temporales y volver a correr el pipeline limpio sobre data/incoming
    shutil.rmtree(temp_root)
    print("\n================ RE-EJECUCIÓN LIMPIA FINAL ================")
    run_pipeline()


if __name__ == "__main__":
    main()
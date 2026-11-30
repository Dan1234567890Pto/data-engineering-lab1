"""
Carga transaccional en PostgreSQL (FULL y APPEND) para Caso 16: Motor Repuestos.
"""

import pandas as pd
import psycopg

ENTIDADES_CONFIG = {
    "clientes": {
        "tabla_aptos": "raw.clientes",
        "cols_aptos": ["id_cliente", "grupo_edad", "genero", "zona"],
        "conflict_aptos": "(id_cliente)",
        "tabla_prob": "raw.clientes_problemas",
        "cols_raw": ["id_cliente", "grupo_edad", "genero", "zona"],
    },
    "productos": {
        "tabla_aptos": "raw.productos",
        "cols_aptos": ["id_producto", "nombre", "categoria", "precio_base"],
        "conflict_aptos": "(id_producto)",
        "tabla_prob": "raw.productos_problemas",
        "cols_raw": ["id_producto", "nombre", "categoria", "precio_base"],
    },
    "campanas": {
        "tabla_aptos": "raw.campanas",
        "cols_aptos": ["id_campana", "periodo", "canal", "inversion"],
        "conflict_aptos": "(id_campana)",
        "tabla_prob": "raw.campanas_problemas",
        "cols_raw": ["id_campana", "periodo", "canal", "inversion"],
    },
    "operaciones": {
        "tabla_aptos": "raw.operaciones",
        "cols_aptos": [
            "id_operacion", "fecha", "id_cliente", "id_producto", "cantidad",
            "precio_unitario", "descuento_pct", "ingreso_neto", "costo_directo",
            "canal", "dispositivo", "id_campana",
        ],
        "conflict_aptos": "(id_operacion)",
        "tabla_prob": "raw.operaciones_problemas",
        "cols_raw": [
            "id_operacion", "fecha", "id_cliente", "id_producto", "cantidad",
            "precio_unitario", "descuento_pct", "ingreso_neto", "costo_directo",
            "canal", "dispositivo", "id_campana",
        ],
    },
    "trafico_web": {
        "tabla_aptos": "raw.trafico_web",
        "cols_aptos": [
            "periodo", "id_campana", "canal", "dispositivo", "grupo_edad", "genero",
            "sesiones", "sesiones_con_compra", "sesiones_rebote", "duracion_total_seg",
        ],
        "conflict_aptos": "(periodo, id_campana, canal, dispositivo, grupo_edad, genero)",
        "tabla_prob": "raw.trafico_web_problemas",
        "cols_raw": [
            "periodo", "id_campana", "canal", "dispositivo", "grupo_edad", "genero",
            "sesiones", "sesiones_con_compra", "sesiones_rebote", "duracion_total_seg",
        ],
    },
}


def limpiar_tablas_motor_repuestos(conexion: psycopg.Connection) -> None:
    """Ejecuta TRUNCATE sobre todas las tablas destino de raw en modo FULL."""
    tablas = []
    for cfg in ENTIDADES_CONFIG.values():
        tablas.append(cfg["tabla_aptos"])
        tablas.append(cfg["tabla_prob"])
    with conexion.cursor() as cur:
        cur.execute(f"TRUNCATE TABLE {', '.join(tablas)} RESTART IDENTITY;")


def cargar_aptos(
    df_aptos_final: pd.DataFrame,
    conexion: psycopg.Connection,
    entidad: str,
    archivo_origen: str,
    hash_archivo: str,
) -> int:
    """Inserta registros APTO omitiendo duplicados mediante ON CONFLICT DO NOTHING."""
    if df_aptos_final.empty:
        return 0

    cfg = ENTIDADES_CONFIG[entidad]
    cols = cfg["cols_aptos"] + ["archivo_origen", "hash_archivo"]
    placeholders = ", ".join(["%s"] * len(cols))
    sql = f"""
        INSERT INTO {cfg['tabla_aptos']} ({', '.join(cols)})
        VALUES ({placeholders})
        ON CONFLICT {cfg['conflict_aptos']} DO NOTHING;
    """

    insertados = 0
    with conexion.cursor() as cur:
        for _, row in df_aptos_final.iterrows():
            valores = [
                row[c].item() if hasattr(row[c], "item") else row[c]
                for c in cfg["cols_aptos"]
            ] + [archivo_origen, hash_archivo]
            cur.execute(sql, tuple(valores))
            insertados += cur.rowcount
    return insertados


def cargar_problemas(
    df_problemas: pd.DataFrame,
    conexion: psycopg.Connection,
    entidad: str,
    archivo_origen: str,
    hash_archivo: str,
) -> int:
    """Inserta RECHAZADO o REVISION omitiendo duplicados por (hash_archivo, source_row_number)."""
    if df_problemas.empty:
        return 0

    cfg = ENTIDADES_CONFIG[entidad]
    cols_db = (
        ["estado_calidad"]
        + [f"{c}_raw" for c in cfg["cols_raw"]]
        + ["motivos_calidad", "archivo_origen", "hash_archivo", "source_row_number"]
    )
    placeholders = ", ".join(["%s"] * len(cols_db))
    sql = f"""
        INSERT INTO {cfg['tabla_prob']} ({', '.join(cols_db)})
        VALUES ({placeholders})
        ON CONFLICT (hash_archivo, source_row_number) DO NOTHING;
    """

    insertados = 0
    with conexion.cursor() as cur:
        for _, row in df_problemas.iterrows():
            valores = (
                [str(row["estado_calidad"])]
                + [row.get(c) for c in cfg["cols_raw"]]
                + [
                    str(row["motivos_calidad"]),
                    archivo_origen,
                    hash_archivo,
                    int(row["_source_record_number"]),
                ]
            )
            cur.execute(sql, tuple(valores))
            insertados += cur.rowcount
    return insertados
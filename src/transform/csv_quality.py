"""
Módulo de metadatos, transformación y validación de calidad con Pandas
para el Caso 16: Motor Repuestos.
"""

from datetime import datetime, timezone
import pandas as pd

METADATA_COLUMNS = ["_source_file", "_source_record_number", "_extracted_at"]


def get_extraction_timestamp() -> str:
    """Genera una marca temporal única en UTC (ISO 8601) para la ejecución."""
    return datetime.now(timezone.utc).isoformat()


def add_source_metadata(
    records: list[dict[str, str]],
    source_file: str,
    extracted_at: str,
) -> list[dict[str, str]]:
    """Añade _source_file, _source_record_number (desde 1) y _extracted_at."""
    enriched_records: list[dict[str, str]] = []
    for index, record in enumerate(records, start=1):
        enriched_record = dict(record)
        enriched_record["_source_file"] = source_file
        enriched_record["_source_record_number"] = index
        enriched_record["_extracted_at"] = extracted_at
        enriched_records.append(enriched_record)
    return enriched_records


def _append_reason(reasons: pd.Series, mask: pd.Series, message: str) -> pd.Series:
    """Agrega un motivo de rechazo a los registros marcados en mask."""
    has_prev = reasons.str.len() > 0
    reasons = reasons.where(~(mask & ~has_prev), message)
    reasons = reasons.where(~(mask & has_prev), reasons + "; " + message)
    return reasons


def _parse_strict_int(series: pd.Series) -> pd.Series:
    """Convierte texto a entero estricto (rechaza decimales como '1.5' o texto 'ABC')."""
    cleaned = series.astype(str).str.strip()
    is_int_pattern = cleaned.str.match(r"^[+-]?\d+$", na=False)
    numeric = pd.to_numeric(cleaned, errors="coerce")
    return numeric.where(is_int_pattern)


def _check_duplicates(
    df_business: pd.DataFrame,
    key_cols: list[str],
    reasons: pd.Series,
    label_key: str,
) -> pd.Series:
    """
    Regla 7:
    - Copia exacta (todas las columnas de negocio iguales): conserva la primera, rechaza posteriores.
    - Misma clave con contenido distinto (conflicto): rechaza todos los registros del conflicto.
    """
    if df_business.empty:
        return reasons

    all_cols = list(df_business.columns)

    # Identificar claves válidas (sin nulos en la clave)
    valid_key_mask = df_business[key_cols].notna().all(axis=1)

    # 1. Conflictos: misma clave, distinta combinación de atributos de negocio
    # Contamos cuántas combinaciones únicas de fila completa existen por cada clave
    dedup_full = df_business[valid_key_mask].drop_duplicates(subset=all_cols)
    conflict_keys = dedup_full[dedup_full.duplicated(subset=key_cols, keep=False)][key_cols].drop_duplicates()

    if not conflict_keys.empty:
        conflict_marker = df_business[key_cols].merge(
            conflict_keys.assign(_is_conflict=True),
            on=key_cols,
            how="left",
        )["_is_conflict"].fillna(False).values
        conflict_mask = pd.Series(conflict_marker, index=df_business.index)
        reasons = _append_reason(
            reasons,
            conflict_mask,
            f"Conflicto de clave duplicada ({label_key}) con datos distintos",
        )
    else:
        conflict_mask = pd.Series(False, index=df_business.index)

    # 2. Copias exactas (excluyendo los que ya entraron en conflicto)
    exact_dup_mask = (
        valid_key_mask
        & (~conflict_mask)
        & df_business.duplicated(subset=all_cols, keep="first")
    )
    reasons = _append_reason(
        reasons,
        exact_dup_mask,
        f"Registro duplicado exacto ({label_key})",
    )
    return reasons


def _split_valid_rejected(
    df_clean: pd.DataFrame,
    df_raw: pd.DataFrame,
    reasons: pd.Series,
    date_cols: list[str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separa registros válidos (con tipos limpios) y rechazados (valores originales + _rejection_reason)."""
    is_valid = reasons == ""
    df_valid = df_clean.loc[is_valid].copy()

    if date_cols:
        for col in date_cols:
            df_valid[col] = df_valid[col].dt.strftime("%Y-%m-%d")

    df_rejected = df_raw.loc[~is_valid].copy()
    df_rejected["_rejection_reason"] = reasons.loc[~is_valid].values
    return df_valid, df_rejected


def _empty_frames(columns: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve DataFrames vacíos con los encabezados esperados."""
    valid_cols = columns + METADATA_COLUMNS
    rejected_cols = columns + METADATA_COLUMNS + ["_rejection_reason"]
    return pd.DataFrame(columns=valid_cols), pd.DataFrame(columns=rejected_cols)


# ==============================================================================
# 1. CLIENTES
# ==============================================================================
def validate_clientes(
    records: list[dict[str, str]],
    source_cols: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame, list[dict]]:
    if not records:
        v, r = _empty_frames(source_cols)
        return v, r, []

    df_raw = pd.DataFrame(records)
    df = df_raw.copy()
    reasons = pd.Series("", index=df.index)

    for col in ["grupo_edad", "genero", "zona"]:
        df[col] = df[col].astype(str).str.strip()

    id_num = _parse_strict_int(df["id_cliente"])
    invalid_id = id_num.isna()
    reasons = _append_reason(reasons, invalid_id, "id_cliente nulo o no entero")
    df["id_cliente"] = id_num.astype("Int64")

    for col in ["grupo_edad", "genero", "zona"]:
        empty_mask = df[col].isna() | (df[col] == "") | (df[col].str.lower() == "nan")
        reasons = _append_reason(reasons, empty_mask, f"{col} obligatorio vacío")

    # Reglas de calidad registradas
    rules_summary = [
        {"regla": "id_cliente entero obligatorio", "incidencias": int(invalid_id.sum())},
        {
            "regla": "grupo_edad, genero y zona no vacíos",
            "incidencias": int(
                (
                    (df["grupo_edad"] == "")
                    | (df["genero"] == "")
                    | (df["zona"] == "")
                ).sum()
            ),
        },
    ]

    before_dup = (reasons != "").sum()
    reasons = _check_duplicates(df[source_cols], ["id_cliente"], reasons, "id_cliente")
    rules_summary.append(
        {"regla": "Unicidad de id_cliente", "incidencias": int((reasons != "").sum() - before_dup)}
    )

    df_valid, df_rejected = _split_valid_rejected(df, df_raw, reasons)
    return df_valid, df_rejected, rules_summary


# ==============================================================================
# 2. PRODUCTOS
# ==============================================================================
def validate_productos(
    records: list[dict[str, str]],
    source_cols: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame, list[dict]]:
    if not records:
        v, r = _empty_frames(source_cols)
        return v, r, []

    df_raw = pd.DataFrame(records)
    df = df_raw.copy()
    reasons = pd.Series("", index=df.index)

    for col in ["nombre", "categoria"]:
        df[col] = df[col].astype(str).str.strip()

    id_num = _parse_strict_int(df["id_producto"])
    invalid_id = id_num.isna()
    reasons = _append_reason(reasons, invalid_id, "id_producto nulo o no entero")
    df["id_producto"] = id_num.astype("Int64")

    empty_txt = (df["nombre"] == "") | (df["categoria"] == "")
    reasons = _append_reason(reasons, empty_txt, "nombre o categoria vacíos")

    precio_num = pd.to_numeric(df["precio_base"].astype(str).str.strip(), errors="coerce")
    invalid_precio = precio_num.isna()
    negative_precio = (~invalid_precio) & (precio_num < 0)
    reasons = _append_reason(reasons, invalid_precio, "precio_base no convertible a número")
    reasons = _append_reason(reasons, negative_precio, "precio_base negativo (< 0)")
    df["precio_base"] = precio_num

    rules_summary = [
        {"regla": "id_producto entero obligatorio", "incidencias": int(invalid_id.sum())},
        {"regla": "nombre y categoria obligatorios", "incidencias": int(empty_txt.sum())},
        {"regla": "precio_base numérico no negativo", "incidencias": int((invalid_precio | negative_precio).sum())},
    ]

    before_dup = (reasons != "").sum()
    reasons = _check_duplicates(df[source_cols], ["id_producto"], reasons, "id_producto")
    rules_summary.append(
        {"regla": "Unicidad de id_producto", "incidencias": int((reasons != "").sum() - before_dup)}
    )

    df_valid, df_rejected = _split_valid_rejected(df, df_raw, reasons)
    return df_valid, df_rejected, rules_summary


# ==============================================================================
# 3. CAMPAÑAS
# ==============================================================================
def validate_campanas(
    records: list[dict[str, str]],
    source_cols: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame, list[dict]]:
    if not records:
        v, r = _empty_frames(source_cols)
        return v, r, []

    df_raw = pd.DataFrame(records)
    df = df_raw.copy()
    reasons = pd.Series("", index=df.index)

    df["id_campana"] = df["id_campana"].astype(str).str.strip()
    df["periodo"] = df["periodo"].astype(str).str.strip()
    df["canal"] = df["canal"].astype(str).str.strip().str.lower()

    empty_id = df["id_campana"] == ""
    reasons = _append_reason(reasons, empty_id, "id_campana obligatorio vacío")

    # Validar periodo AAAA-MM
    periodo_fmt = df["periodo"].str.match(r"^\d{4}-(0[1-9]|1[0-2])$", na=False)
    periodo_dt = pd.to_datetime(df["periodo"] + "-01", format="%Y-%m-%d", errors="coerce")
    invalid_periodo = (~periodo_fmt) | periodo_dt.isna()
    reasons = _append_reason(reasons, invalid_periodo, "periodo inválido (esperado AAAA-MM)")

    empty_canal = df["canal"] == ""
    reasons = _append_reason(reasons, empty_canal, "canal obligatorio vacío")

    inv_num = pd.to_numeric(df["inversion"].astype(str).str.strip(), errors="coerce")
    invalid_inv = inv_num.isna()
    negative_inv = (~invalid_inv) & (inv_num < 0)
    reasons = _append_reason(reasons, invalid_inv, "inversion no convertible a número")
    reasons = _append_reason(reasons, negative_inv, "inversion negativa (< 0)")
    df["inversion"] = inv_num

    rules_summary = [
        {"regla": "id_campana texto obligatorio", "incidencias": int(empty_id.sum())},
        {"regla": "periodo formato AAAA-MM válido", "incidencias": int(invalid_periodo.sum())},
        {"regla": "canal normalizado no vacío", "incidencias": int(empty_canal.sum())},
        {"regla": "inversion numérica no negativa", "incidencias": int((invalid_inv | negative_inv).sum())},
    ]

    before_dup = (reasons != "").sum()
    df_dup_check = df[source_cols].copy()
    df_dup_check.loc[empty_id, "id_campana"] = pd.NA
    reasons = _check_duplicates(df_dup_check, ["id_campana"], reasons, "id_campana")
    rules_summary.append(
        {"regla": "Unicidad de id_campana", "incidencias": int((reasons != "").sum() - before_dup)}
    )

    df_valid, df_rejected = _split_valid_rejected(df, df_raw, reasons)
    return df_valid, df_rejected, rules_summary


# ==============================================================================
# 4. OPERACIONES
# ==============================================================================
def validate_operaciones(
    records: list[dict[str, str]],
    source_cols: list[str],
    valid_clientes: pd.DataFrame,
    valid_productos: pd.DataFrame,
    valid_campanas: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, list[dict]]:
    if not records:
        v, r = _empty_frames(source_cols)
        return v, r, []

    df_raw = pd.DataFrame(records)
    df = df_raw.copy()
    reasons = pd.Series("", index=df.index)

    # Normalizaciones de texto (sin alterar id_campana)
    df["canal"] = df["canal"].astype(str).str.strip().str.lower()
    df["dispositivo"] = df["dispositivo"].astype(str).str.strip().str.lower()
    df["id_campana"] = df["id_campana"].astype(str).str.strip()

    # Claves enteras
    id_op = _parse_strict_int(df["id_operacion"])
    invalid_op = id_op.isna()
    reasons = _append_reason(reasons, invalid_op, "id_operacion nulo o no entero")
    df["id_operacion"] = id_op.astype("Int64")

    id_cli = _parse_strict_int(df["id_cliente"])
    invalid_cli_type = id_cli.isna()
    reasons = _append_reason(reasons, invalid_cli_type, "id_cliente nulo o no entero")
    df["id_cliente"] = id_cli.astype("Int64")

    id_prod = _parse_strict_int(df["id_producto"])
    invalid_prod_type = id_prod.isna()
    reasons = _append_reason(reasons, invalid_prod_type, "id_producto nulo o no entero")
    df["id_producto"] = id_prod.astype("Int64")

    # Fecha válida AAAA-MM-DD
    fecha_raw = df["fecha"].astype(str).str.strip()
    fecha_fmt = fecha_raw.str.match(r"^\d{4}-\d{2}-\d{2}$", na=False)
    fecha_dt = pd.to_datetime(fecha_raw, format="%Y-%m-%d", errors="coerce")
    invalid_fecha = (~fecha_fmt) | fecha_dt.isna()
    reasons = _append_reason(reasons, invalid_fecha, "fecha inválida (esperado AAAA-MM-DD)")
    df["fecha"] = fecha_dt

    # Cantidad entero > 0
    cant = _parse_strict_int(df["cantidad"])
    invalid_cant_type = cant.isna()
    invalid_cant_range = (~invalid_cant_type) & (cant <= 0)
    reasons = _append_reason(reasons, invalid_cant_type, "cantidad no convertible a entero")
    reasons = _append_reason(reasons, invalid_cant_range, "cantidad debe ser mayor que 0")
    df["cantidad"] = cant.astype("Int64")

    # Importes decimales >= 0
    money_incidencias = 0
    for col in ["precio_unitario", "ingreso_neto", "costo_directo"]:
        num_val = pd.to_numeric(df[col].astype(str).str.strip(), errors="coerce")
        inv_type = num_val.isna()
        inv_neg = (~inv_type) & (num_val < 0)
        reasons = _append_reason(reasons, inv_type, f"{col} no convertible a número")
        reasons = _append_reason(reasons, inv_neg, f"{col} negativo (< 0)")
        df[col] = num_val
        money_incidencias += int((inv_type | inv_neg).sum())

    # Descuento entre 0 y 1
    desc = pd.to_numeric(df["descuento_pct"].astype(str).str.strip(), errors="coerce")
    invalid_desc_type = desc.isna()
    invalid_desc_range = (~invalid_desc_type) & ((desc < 0) | (desc > 1))
    reasons = _append_reason(reasons, invalid_desc_type, "descuento_pct no convertible a número")
    reasons = _append_reason(reasons, invalid_desc_range, "descuento_pct fuera de rango [0, 1]")
    df["descuento_pct"] = desc

    # Integridad referencial: clientes y productos
    valid_cli_ids = set(valid_clientes["id_cliente"].dropna().astype(int))
    missing_cli = (~invalid_cli_type) & (~df["id_cliente"].isin(valid_cli_ids))
    reasons = _append_reason(reasons, missing_cli, "id_cliente sin referencia válida en clientes")

    valid_prod_ids = set(valid_productos["id_producto"].dropna().astype(int))
    missing_prod = (~invalid_prod_type) & (~df["id_producto"].isin(valid_prod_ids))
    reasons = _append_reason(reasons, missing_prod, "id_producto sin referencia válida en productos")

    # Regla 6: Coherencia canal directo vs campañas digitales
    is_directo = df["canal"] == "directo"
    bad_directo = is_directo & (
        (df["dispositivo"] != "no aplica") | (df["id_campana"] != "SIN_CAMPANA")
    )
    reasons = _append_reason(
        reasons,
        bad_directo,
        "Canal directo requiere dispositivo='no aplica' e id_campana='SIN_CAMPANA'",
    )

    # Ventas digitales (canal != directo)
    is_digital = ~is_directo
    camp_lookup = valid_campanas.set_index("id_campana")[["canal", "periodo"]].to_dict("index")
    op_periodo = df["fecha"].dt.strftime("%Y-%m")

    bad_camp_ref = pd.Series(False, index=df.index)
    bad_camp_coherence = pd.Series(False, index=df.index)

    for idx in df.index[is_digital]:
        camp_id = df.at[idx, "id_campana"]
        if camp_id not in camp_lookup:
            bad_camp_ref.at[idx] = True
        else:
            camp_info = camp_lookup[camp_id]
            same_canal = df.at[idx, "canal"] == camp_info["canal"]
            same_periodo = pd.notna(op_periodo.at[idx]) and (op_periodo.at[idx] == camp_info["periodo"])
            if not (same_canal and same_periodo):
                bad_camp_coherence.at[idx] = True

    reasons = _append_reason(reasons, bad_camp_ref, "id_campana digital sin referencia válida en campanas")
    reasons = _append_reason(
        reasons,
        bad_camp_coherence,
        "Incoherencia de canal o periodo entre operación y campaña",
    )

    rules_summary = [
        {"regla": "id_operacion entero obligatorio", "incidencias": int(invalid_op.sum())},
        {"regla": "fecha válida AAAA-MM-DD", "incidencias": int(invalid_fecha.sum())},
        {"regla": "cantidad entero > 0", "incidencias": int((invalid_cant_type | invalid_cant_range).sum())},
        {"regla": "precio_unitario, ingreso_neto, costo_directo >= 0", "incidencias": money_incidencias},
        {"regla": "descuento_pct entre 0 y 1", "incidencias": int((invalid_desc_type | invalid_desc_range).sum())},
        {"regla": "Referencia válida a clientes y productos", "incidencias": int((missing_cli | missing_prod).sum())},
        {"regla": "Coherencia canal directo y campaña digital", "incidencias": int((bad_directo | bad_camp_ref | bad_camp_coherence).sum())},
    ]

    before_dup = (reasons != "").sum()
    reasons = _check_duplicates(df[source_cols], ["id_operacion"], reasons, "id_operacion")
    rules_summary.append(
        {"regla": "Unicidad de id_operacion", "incidencias": int((reasons != "").sum() - before_dup)}
    )

    df_valid, df_rejected = _split_valid_rejected(df, df_raw, reasons, date_cols=["fecha"])
    return df_valid, df_rejected, rules_summary


# ==============================================================================
# 5. TRÁFICO WEB
# ==============================================================================
def validate_trafico_web(
    records: list[dict[str, str]],
    source_cols: list[str],
    valid_campanas: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, list[dict]]:
    if not records:
        v, r = _empty_frames(source_cols)
        return v, r, []

    df_raw = pd.DataFrame(records)
    df = df_raw.copy()
    reasons = pd.Series("", index=df.index)

    df["periodo"] = df["periodo"].astype(str).str.strip()
    df["id_campana"] = df["id_campana"].astype(str).str.strip()
    df["canal"] = df["canal"].astype(str).str.strip().str.lower()
    df["dispositivo"] = df["dispositivo"].astype(str).str.strip().str.lower()
    df["grupo_edad"] = df["grupo_edad"].astype(str).str.strip()
    df["genero"] = df["genero"].astype(str).str.strip()

    # Periodo AAAA-MM válido
    periodo_fmt = df["periodo"].str.match(r"^\d{4}-(0[1-9]|1[0-2])$", na=False)
    periodo_dt = pd.to_datetime(df["periodo"] + "-01", format="%Y-%m-%d", errors="coerce")
    invalid_periodo = (~periodo_fmt) | periodo_dt.isna()
    reasons = _append_reason(reasons, invalid_periodo, "periodo inválido (esperado AAAA-MM)")

    # Categorías no vacías
    empty_cat = (
        (df["canal"] == "")
        | (df["dispositivo"] == "")
        | (df["grupo_edad"] == "")
        | (df["genero"] == "")
    )
    reasons = _append_reason(reasons, empty_cat, "Categoría obligatoria vacía (canal/dispositivo/edad/genero)")

    # Conteos enteros >= 0
    count_cols = ["sesiones", "sesiones_con_compra", "sesiones_rebote", "duracion_total_seg"]
    count_incidencias = 0
    for col in count_cols:
        num_val = _parse_strict_int(df[col])
        inv_type = num_val.isna()
        inv_neg = (~inv_type) & (num_val < 0)
        reasons = _append_reason(reasons, inv_type, f"{col} no convertible a entero")
        reasons = _append_reason(reasons, inv_neg, f"{col} negativo (< 0)")
        df[col] = num_val.astype("Int64")
        count_incidencias += int((inv_type | inv_neg).sum())

    # Regla 5: compras y rebotes no pueden superar sesiones
    valid_counts = df[["sesiones", "sesiones_con_compra", "sesiones_rebote"]].notna().all(axis=1)
    bad_compra_ratio = valid_counts & (df["sesiones_con_compra"] > df["sesiones"])
    bad_rebote_ratio = valid_counts & (df["sesiones_rebote"] > df["sesiones"])
    reasons = _append_reason(reasons, bad_compra_ratio, "sesiones_con_compra supera sesiones")
    reasons = _append_reason(reasons, bad_rebote_ratio, "sesiones_rebote supera sesiones")

    # Referencia y coherencia con campañas válidas
    camp_lookup = valid_campanas.set_index("id_campana")[["canal", "periodo"]].to_dict("index")
    bad_camp_ref = pd.Series(False, index=df.index)
    bad_camp_coherence = pd.Series(False, index=df.index)

    for idx in df.index:
        camp_id = df.at[idx, "id_campana"]
        if camp_id not in camp_lookup:
            bad_camp_ref.at[idx] = True
        else:
            camp_info = camp_lookup[camp_id]
            if df.at[idx, "canal"] != camp_info["canal"] or df.at[idx, "periodo"] != camp_info["periodo"]:
                bad_camp_coherence.at[idx] = True

    reasons = _append_reason(reasons, bad_camp_ref, "id_campana sin referencia válida en campanas")
    reasons = _append_reason(reasons, bad_camp_coherence, "Incoherencia de canal o periodo con campanas")

    rules_summary = [
        {"regla": "periodo formato AAAA-MM válido", "incidencias": int(invalid_periodo.sum())},
        {"regla": "Categorías obligatorias no vacías", "incidencias": int(empty_cat.sum())},
        {"regla": "Conteos de tráfico enteros >= 0", "incidencias": count_incidencias},
        {"regla": "compras <= sesiones y rebotes <= sesiones", "incidencias": int((bad_compra_ratio | bad_rebote_ratio).sum())},
        {"regla": "Referencia y coherencia con campanas", "incidencias": int((bad_camp_ref | bad_camp_coherence).sum())},
    ]

    # Clave compuesta: periodo + id_campana + dispositivo + grupo_edad + genero
    composite_key = ["periodo", "id_campana", "dispositivo", "grupo_edad", "genero"]
    before_dup = (reasons != "").sum()
    reasons = _check_duplicates(df[source_cols], composite_key, reasons, "+".join(composite_key))
    rules_summary.append(
        {"regla": "Unicidad de clave compuesta de tráfico", "incidencias": int((reasons != "").sum() - before_dup)}
    )

    df_valid, df_rejected = _split_valid_rejected(df, df_raw, reasons)
    return df_valid, df_rejected, rules_summary
"""
Clasificación en 3 estados (APTO, RECHAZADO, REVISION) para Caso 16: Motor Repuestos.
"""

from typing import Any
import pandas as pd


def transform_entidad(records: list[dict[str, Any]], entidad: str) -> pd.DataFrame:
    """Tipa y normaliza los registros extraídos según la entidad de Motor Repuestos."""
    df = pd.DataFrame(records)
    if df.empty:
        return df

    out = pd.DataFrame()
    if "_source_record_number" in df.columns:
        out["_source_record_number"] = df["_source_record_number"].astype(int)
    else:
        out["_source_record_number"] = range(1, len(df) + 1)

    if entidad == "clientes":
        out["id_cliente"] = pd.to_numeric(df["id_cliente"], errors="coerce")
        out["grupo_edad"] = df["grupo_edad"].fillna("").astype(str).str.strip()
        out["genero"] = df["genero"].fillna("").astype(str).str.strip()
        out["zona"] = df["zona"].fillna("").astype(str).str.strip()

    elif entidad == "productos":
        out["id_producto"] = pd.to_numeric(df["id_producto"], errors="coerce")
        out["nombre"] = df["nombre"].fillna("").astype(str).str.strip()
        out["categoria"] = df["categoria"].fillna("").astype(str).str.strip()
        out["precio_base"] = pd.to_numeric(df["precio_base"], errors="coerce")

    elif entidad == "campanas":
        out["id_campana"] = df["id_campana"].fillna("").astype(str).str.strip()
        out["periodo"] = df["periodo"].fillna("").astype(str).str.strip()
        out["canal"] = df["canal"].fillna("").astype(str).str.strip().str.lower()
        out["inversion"] = pd.to_numeric(df["inversion"], errors="coerce")

    elif entidad == "operaciones":
        out["id_operacion"] = pd.to_numeric(df["id_operacion"], errors="coerce")
        out["fecha"] = pd.to_datetime(df["fecha"], format="%Y-%m-%d", errors="coerce")
        out["id_cliente"] = pd.to_numeric(df["id_cliente"], errors="coerce")
        out["id_producto"] = pd.to_numeric(df["id_producto"], errors="coerce")
        out["cantidad"] = pd.to_numeric(df["cantidad"], errors="coerce")
        out["precio_unitario"] = pd.to_numeric(df["precio_unitario"], errors="coerce")
        out["descuento_pct"] = pd.to_numeric(df["descuento_pct"], errors="coerce")
        out["ingreso_neto"] = pd.to_numeric(df["ingreso_neto"], errors="coerce")
        out["costo_directo"] = pd.to_numeric(df["costo_directo"], errors="coerce")
        out["canal"] = df["canal"].fillna("").astype(str).str.strip().str.lower()
        out["dispositivo"] = df["dispositivo"].fillna("").astype(str).str.strip().str.lower()
        out["id_campana"] = df["id_campana"].fillna("").astype(str).str.strip()

    elif entidad == "trafico_web":
        out["periodo"] = df["periodo"].fillna("").astype(str).str.strip()
        out["id_campana"] = df["id_campana"].fillna("").astype(str).str.strip()
        out["canal"] = df["canal"].fillna("").astype(str).str.strip().str.lower()
        out["dispositivo"] = df["dispositivo"].fillna("").astype(str).str.strip().str.lower()
        out["grupo_edad"] = df["grupo_edad"].fillna("").astype(str).str.strip()
        out["genero"] = df["genero"].fillna("").astype(str).str.strip()
        out["sesiones"] = pd.to_numeric(df["sesiones"], errors="coerce")
        out["sesiones_con_compra"] = pd.to_numeric(df["sesiones_con_compra"], errors="coerce")
        out["sesiones_rebote"] = pd.to_numeric(df["sesiones_rebote"], errors="coerce")
        out["duracion_total_seg"] = pd.to_numeric(df["duracion_total_seg"], errors="coerce")

    return out


def diagnosticar_calidad_detallada(
    df_tipado: pd.DataFrame,
    entidad: str,
    refs: dict[str, set[Any]] | None = None,
) -> pd.DataFrame:
    """Evalúa reglas críticas (RECHAZADO) y alertas analíticas (REVISION)."""
    refs = refs or {}
    diagnosticos = []

    key_cols = {
        "clientes": ["id_cliente"],
        "productos": ["id_producto"],
        "campanas": ["id_campana"],
        "operaciones": ["id_operacion"],
        "trafico_web": ["periodo", "id_campana", "canal", "dispositivo", "grupo_edad", "genero"],
    }[entidad]

    duplicados = df_tipado.duplicated(subset=key_cols, keep="first")

    for idx, row in df_tipado.iterrows():
        criticos: list[str] = []
        alertas: list[str] = []

        if duplicados.loc[idx]:
            criticos.append(f"clave duplicada intra-archivo ({', '.join(key_cols)})")

        if entidad == "clientes":
            if pd.isna(row["id_cliente"]) or row["id_cliente"] <= 0:
                criticos.append("id_cliente inválido")
            if not row["grupo_edad"] or not row["genero"] or not row["zona"]:
                criticos.append("atributos demográficos/zona vacíos")

        elif entidad == "productos":
            if pd.isna(row["id_producto"]) or row["id_producto"] <= 0:
                criticos.append("id_producto inválido")
            if not row["nombre"] or not row["categoria"]:
                criticos.append("nombre o categoría vacío")
            if pd.isna(row["precio_base"]) or row["precio_base"] < 0:
                criticos.append("precio_base negativo o inválido")
            elif row["precio_base"] == 0:
                alertas.append("precio_base en cero (revisar catálogo)")

        elif entidad == "campanas":
            if not row["id_campana"]:
                criticos.append("id_campana vacío")
            if len(row["periodo"]) != 7 or "-" not in row["periodo"]:
                criticos.append("periodo inválido (esperado AAAA-MM)")
            if not row["canal"]:
                criticos.append("canal vacío")
            if pd.isna(row["inversion"]) or row["inversion"] < 0:
                criticos.append("inversion negativa o inválida")
            elif row["inversion"] == 0 and row["canal"] != "directo":
                alertas.append("campaña digital con inversión cero")

        elif entidad == "operaciones":
            if pd.isna(row["id_operacion"]) or row["id_operacion"] <= 0:
                criticos.append("id_operacion inválido")
            if pd.isna(row["fecha"]):
                criticos.append("fecha inválida (esperado AAAA-MM-DD)")
            if pd.isna(row["cantidad"]) or row["cantidad"] <= 0:
                criticos.append("cantidad debe ser > 0")
            if pd.isna(row["precio_unitario"]) or row["precio_unitario"] < 0:
                criticos.append("precio_unitario inválido")
            if pd.isna(row["descuento_pct"]) or not (0 <= row["descuento_pct"] <= 1):
                criticos.append("descuento_pct fuera de [0, 1]")
            if pd.isna(row["ingreso_neto"]) or row["ingreso_neto"] < 0:
                criticos.append("ingreso_neto negativo o inválido")
            if pd.isna(row["costo_directo"]) or row["costo_directo"] < 0:
                criticos.append("costo_directo negativo o inválido")

            if "clientes" in refs and (pd.isna(row["id_cliente"]) or int(row["id_cliente"]) not in refs["clientes"]):
                criticos.append("id_cliente sin referencia válida")
            if "productos" in refs and (pd.isna(row["id_producto"]) or int(row["id_producto"]) not in refs["productos"]):
                criticos.append("id_producto sin referencia válida")
            if "campanas" in refs and row["id_campana"] not in refs["campanas"] and row["id_campana"] != "SIN_CAMPANA":
                criticos.append("id_campana sin referencia válida")

            if row["canal"] == "directo" and (row["dispositivo"] != "no aplica" or row["id_campana"] != "SIN_CAMPANA"):
                criticos.append("incoherencia canal directo vs dispositivo/campaña")

            # Alertas de negocio -> REVISION
            if not criticos:
                if row["descuento_pct"] >= 0.35:
                    alertas.append("descuento elevado (>= 35%)")
                if row["ingreso_neto"] < row["costo_directo"]:
                    alertas.append("margen negativo (ingreso_neto < costo_directo)")
                if row["cantidad"] >= 20:
                    alertas.append("cantidad atípica en operación (>= 20 unidades)")

        elif entidad == "trafico_web":
            if len(row["periodo"]) != 7 or "-" not in row["periodo"]:
                criticos.append("periodo inválido (esperado AAAA-MM)")
            if "campanas" in refs and row["id_campana"] not in refs["campanas"] and row["id_campana"] != "SIN_CAMPANA":
                criticos.append("id_campana sin referencia válida")
            if pd.isna(row["sesiones"]) or row["sesiones"] < 0:
                criticos.append("sesiones inválidas")
            if pd.isna(row["sesiones_con_compra"]) or row["sesiones_con_compra"] < 0:
                criticos.append("sesiones_con_compra inválidas")
            if pd.isna(row["sesiones_rebote"]) or row["sesiones_rebote"] < 0:
                criticos.append("sesiones_rebote inválidas")
            if pd.isna(row["duracion_total_seg"]) or row["duracion_total_seg"] < 0:
                criticos.append("duracion_total_seg inválida")
            if not pd.isna(row["sesiones"]) and not pd.isna(row["sesiones_con_compra"]):
                if row["sesiones_con_compra"] > row["sesiones"]:
                    criticos.append("sesiones_con_compra supera sesiones")
            if not pd.isna(row["sesiones"]) and not pd.isna(row["sesiones_rebote"]):
                if row["sesiones_rebote"] > row["sesiones"]:
                    criticos.append("sesiones_rebote supera sesiones")

            # Alertas de negocio -> REVISION
            if not criticos and row["sesiones"] > 0:
                if (row["sesiones_rebote"] / row["sesiones"]) >= 0.85:
                    alertas.append("tasa de rebote elevada (>= 85%)")
                if row["duracion_total_seg"] == 0:
                    alertas.append("sesiones registradas con duración total 0 seg")

        diagnosticos.append(
            {
                "_source_record_number": int(row["_source_record_number"]),
                "errores_criticos": criticos,
                "alertas_revision": alertas,
            }
        )

    return pd.DataFrame(diagnosticos)


def aplicar_politica_calidad(df_diagnostico: pd.DataFrame) -> pd.DataFrame:
    """Clasifica cada fila en APTO, RECHAZADO o REVISION."""
    filas = []
    for _, row in df_diagnostico.iterrows():
        if row["errores_criticos"]:
            estado = "RECHAZADO"
            motivos = "; ".join(row["errores_criticos"])
        elif row["alertas_revision"]:
            estado = "REVISION"
            motivos = "; ".join(row["alertas_revision"])
        else:
            estado = "APTO"
            motivos = ""
        filas.append(
            {
                "_source_record_number": int(row["_source_record_number"]),
                "estado_calidad": estado,
                "motivos_calidad": motivos,
            }
        )
    return pd.DataFrame(filas)


def preparar_aptos(df_tipado: pd.DataFrame, df_clasificado: pd.DataFrame, entidad: str) -> pd.DataFrame:
    """Filtra registros APTO y convierte sus tipos finales para PostgreSQL."""
    merged = df_tipado.merge(df_clasificado, on="_source_record_number", how="inner")
    aptos = merged[merged["estado_calidad"] == "APTO"].copy()
    if aptos.empty:
        return pd.DataFrame()

    if entidad == "clientes":
        aptos["id_cliente"] = aptos["id_cliente"].astype(int)
        cols = ["id_cliente", "grupo_edad", "genero", "zona"]
    elif entidad == "productos":
        aptos["id_producto"] = aptos["id_producto"].astype(int)
        aptos["precio_base"] = aptos["precio_base"].round(2)
        cols = ["id_producto", "nombre", "categoria", "precio_base"]
    elif entidad == "campanas":
        aptos["inversion"] = aptos["inversion"].round(2)
        cols = ["id_campana", "periodo", "canal", "inversion"]
    elif entidad == "operaciones":
        aptos["id_operacion"] = aptos["id_operacion"].astype(int)
        aptos["fecha"] = aptos["fecha"].dt.date
        aptos["id_cliente"] = aptos["id_cliente"].astype(int)
        aptos["id_producto"] = aptos["id_producto"].astype(int)
        aptos["cantidad"] = aptos["cantidad"].astype(int)
        aptos["precio_unitario"] = aptos["precio_unitario"].round(2)
        aptos["descuento_pct"] = aptos["descuento_pct"].round(4)
        aptos["ingreso_neto"] = aptos["ingreso_neto"].round(2)
        aptos["costo_directo"] = aptos["costo_directo"].round(2)
        cols = [
            "id_operacion", "fecha", "id_cliente", "id_producto", "cantidad",
            "precio_unitario", "descuento_pct", "ingreso_neto", "costo_directo",
            "canal", "dispositivo", "id_campana",
        ]
    else:  # trafico_web
        for c in ["sesiones", "sesiones_con_compra", "sesiones_rebote", "duracion_total_seg"]:
            aptos[c] = aptos[c].astype(int)
        cols = [
            "periodo", "id_campana", "canal", "dispositivo", "grupo_edad", "genero",
            "sesiones", "sesiones_con_compra", "sesiones_rebote", "duracion_total_seg",
        ]

    return aptos[cols].reset_index(drop=True)


def construir_vista_investigacion(
    records: list[dict[str, Any]], df_clasificado: pd.DataFrame
) -> pd.DataFrame:
    """Preserva valores crudos originales para RECHAZADO y REVISION."""
    df_raw = pd.DataFrame(records)
    if df_raw.empty:
        return pd.DataFrame()
    if "_source_record_number" in df_raw.columns:
        df_raw["_source_record_number"] = df_raw["_source_record_number"].astype(int)
    else:
        df_raw["_source_record_number"] = range(1, len(df_raw) + 1)
    merged = df_raw.merge(df_clasificado, on="_source_record_number", how="inner")
    return merged[merged["estado_calidad"].isin(["RECHAZADO", "REVISION"])].copy()


def separar_por_estado(df_investigacion: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separa df_investigacion en (df_rechazados_final, df_revision_final)."""
    if df_investigacion.empty:
        return pd.DataFrame(), pd.DataFrame()
    rech = df_investigacion[df_investigacion["estado_calidad"] == "RECHAZADO"].reset_index(drop=True)
    rev = df_investigacion[df_investigacion["estado_calidad"] == "REVISION"].reset_index(drop=True)
    return rech, rev
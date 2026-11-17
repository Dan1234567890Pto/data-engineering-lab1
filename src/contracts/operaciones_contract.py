"""
Contrato estructural para la fuente: operaciones_sql_export.csv
"""

REQUIRED_COLUMNS: list[str] = [
    "id_operacion",
    "fecha",
    "id_cliente",
    "id_producto",
    "cantidad",
    "precio_unitario",
    "descuento_pct",
    "ingreso_neto",
    "costo_directo",
    "canal",
    "dispositivo",
    "id_campana",
]
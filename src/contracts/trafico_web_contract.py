"""
Contrato estructural para la fuente: trafico_web.csv
"""

REQUIRED_COLUMNS: list[str] = [
    "periodo",
    "id_campana",
    "canal",
    "dispositivo",
    "grupo_edad",
    "genero",
    "sesiones",
    "sesiones_con_compra",
    "sesiones_rebote",
    "duracion_total_seg",
]
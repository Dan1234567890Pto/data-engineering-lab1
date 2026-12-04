"""
Contrato estructural de la fuente ventas.csv

Politica del contrato:

el contrato sera estricto
- cuando falta una columna -> ERROR
- cuando aparece una columna desconocida -> ERROR
- hay un encabezado duplicado -> ERROR

Los siguientes casos pueden pasar:

- fecha invalida ->
- Precio -> ABC
- Cantidad negativa
- NULL

porque son problemas de contenido, no de estructura


"""

REQUIRED_COLUMNS = [
    "venta_id",
    "linea_id",
    "fecha",
    "cliente_id",
    "producto_id",
    "sucursal_id",
    "cantidad",
    "precio_unitario",
    "descuento_pct",
]

# el contrato define "que esperamos" mientras que el esctractor define "como leemos el csv"

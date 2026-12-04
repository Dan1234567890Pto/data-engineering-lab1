"""
Pensar en un set como una coleccion donde :

    1. No import el orden
    2. No se permiten elementos duplicados
    3. Son útiles para responder preguntas de pertenencia, como "¿que falta?, ¿está este elemento en el conjunto?, ¿que sobra?"

"""

columns = ["venta_id", "fecha", "producto_id", "fecha"]

print(columns)
print(set(columns)) # convierte la lista en un set, eliminando duplicados

# 
# Ejercicio parecido a lo trabajado en el extractor de csv, pero con sets
#

requires_columns = [
    "venta_id",
    "fecha",
    "product_id",
]

actual_columns = [
    "venta_id",
    "product_id",
]


required_set = set(requires_columns)
actual_set = set(actual_columns)

print( required_set)
print(actual_set)
print(required_set - actual_set)
print(actual_set - required_set)

actual_columns = [
    
    "venta_id",
    "fecha",
    "product_id",
    "comentario"
]

actual_set = set(actual_columns)

print(required_set - actual_set)
print(actual_set - required_set)

#No se encuentran columnas faltantes
missing_columns = required_set - actual_set


print(f"Faltan las columnas: {missing_columns}")
#se encuantra la columna faltante "comentario"
actual_columns = [
    
    "venta_id",
    "fecha",
    "comentario"
]

actual_set = set(actual_columns)
missing_columns = required_set - actual_set

print(f"Faltan las columnas: {missing_columns}")

# columnas extras
actual_columns = [
    
    "venta_id",
    "fecha",
    "product_id",
    "comentario"
]

actual_set = set(actual_columns)

extra_columns = actual_set - required_set
print(f"Sobran las columnas: {extra_columns}")
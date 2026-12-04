def validate_columns(
    actual_columns: list[str],
    required_columns: list[str],

)-> None:
    # guardamos en una variable el equivalente a un set la lista de actual columns y required columns
    actual_set = set(actual_columns)
    required_set = set(required_columns)

    missing_columns = required_set - actual_set
    
    seen_columns: set[str] = set()
    duplicated_columns: set[str] = set()
    for columns in actual_columns:
        if columns in seen_columns:
            duplicated_columns.add(columns)
        else:
                seen_columns.add(columns)
    if missing_columns or duplicated_columns:
        message = "El archivo no cumple con el contrato"
        if missing_columns:
            message += f"\nColumnas faltantes: {sorted(missing_columns)}"
        if duplicated_columns:
            message += f"\nColumnas duplicadas: {sorted(duplicated_columns)}"
        raise ValueError(message)

print("=============================caso 1======================================")

required_columns=[
    "venta_id",
    "fecha",
    "producto_id",
]

actual_columns=[
    "venta_id",
    "fecha",
    "producto_id",
]

validate_columns(actual_columns, required_columns)
"""
print("Termina el caso - Estructura correcta")
print("\n=============================caso 2======================================")


required_columns=[
    "venta_id",
    "fecha",
    "producto_id",
]

actual_columns=[
    "venta_id",
    "fecha",
    "producto_id",
    "fecha",
    "venta_id",
]

validate_columns(actual_columns, required_columns)
print("Termina el caso ")
"""
"""
print("\n=============================caso 3======================================")


required_columns=[
    "venta_id",
    "fecha",
    "producto_id",
]

actual_columns=[
    "fecha",
    "producto_id",
]

validate_columns(actual_columns, required_columns)
print("Termina el caso")
"""

# print("\n=============================caso 4======================================")


# required_columns=[
#     "venta_id",
#     "fecha",
#     "producto_id",
# ]

# actual_columns=[
#     "fecha",
#     "producto_id",
#     "fecha",
# ]

# validate_columns(actual_columns, required_columns)
# print("Termina el caso")

print("\n=============================caso 4======================================")


required_columns=[
    "venta_id",
    "fecha",
    "producto_id",
]

actual_columns=[
    "venta_id",
    "fecha",
    "producto_id",
    "Comentarios"
]

validate_columns(actual_columns, required_columns)
print("Termina el caso")

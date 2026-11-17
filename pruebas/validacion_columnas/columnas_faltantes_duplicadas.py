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
        
    if missing_columns:
        raise ValueError(
            f"Columnas obligatorias faltantes: {sorted(missing_columns)}"
        )
    if duplicated_columns:
        raise ValueError(
            f"Columnas duplicadas: {sorted(duplicated_columns)}"
        )
    
#=============================caso 1======================================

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

validate_columns(required_columns, actual_columns)


print("Estructura correcta")

#=============================caso 2======================================

actual_columns=[
    "venta_id",
    "fecha",
    "producto_id",
    "fecha",
]

validate_columns(required_columns, actual_columns)

print("Estructura correcta")

import pandas as pd

"""
transformaciones de los datos de ventas 

"""
def transform_ventas(records: list[dict])-> pd.DataFrame:
    """
    convierte los registros extraidos en un dataframe 
    y realiza las converciones iniciales de tipos de ventas 
    
    """
    df_ventas = pd.DataFrame(records)

    df_ventas["source_raw_number"] = df_ventas["source_raw_number"].astype(int)

    df_ventas["cantidad"] = pd.to_numeric(df_ventas["cantidad"], errors="coerce")
    
    df_ventas["precio_unitario"] = pd.to_numeric(df_ventas["precio_unitario"], errors= "coerce")

    df_ventas["fecha"] = pd.to_datetime( df_ventas["fecha"], format= "%Y-%m-%d", errors="coerce")

    df_ventas["descuento_pct"] = pd.to_numeric(df_ventas["descuento_pct"], errors="coerce")

    return df_ventas



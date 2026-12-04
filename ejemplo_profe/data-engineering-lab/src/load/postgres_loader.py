import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def conectar_postgres():
    """Establece una conexion con postgresSQL"""

    dbname = os.getenv("POSTGRES_DATABASE")
    user = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")

    if not all([dbname, user, password]):
        raise ValueError("Faltan variables de configuracion para postgreSQL")

    conexion = psycopg.connect(
        host="localhost",
        port=5433,
        dbname=dbname,
        user=user,
        password=password,
    )

    return conexion


def limpiar_ventas(conexion):
    """
    Vacia ambas tablas antes de una carga FULL
    """

    with conexion.cursor() as cursor:
        cursor.execute("TRUNCATE TABLE raw.ventas, raw.ventas_problemas")


def cargar_ventas_aptas(df_aptos, conexion):
    """Guarda las ventas aptas usando la conexion recibida"""

    sql = """
            INSERT INTO raw.ventas(source_raw_number,estado_calidad,venta_id,
            linea_id,fecha,cliente_id,producto_id,sucursal_id,
            cantidad,precio_unitario,descuento_pct)
            VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (venta_id, linea_id)
            DO NOTHING
          """

    registros_insertados = 0
    with conexion.cursor() as cursor:
        for fila in df_aptos.itertuples(index=False):
            valores = (
                int(fila.source_raw_number),
                fila.estado_calidad,
                fila.venta_id,
                fila.linea_id,
                fila.fecha.date(),
                fila.cliente_id,
                fila.producto_id,
                fila.sucursal_id,
                int(fila.cantidad),
                float(fila.precio_unitario),
                int(fila.descuento_pct),
            )

            cursor.execute(sql, valores)
            registros_insertados += cursor.rowcount

    return registros_insertados


def cargar_ventas_incremental(df_aptos, conexion):
    """Inserta ventas nuevas y actualiza existentes si cambiaron"""
    afectados = 0
    sin_cambios = 0

    sql_upsert = """
        INSERT INTO raw.ventas (
            source_raw_number,
            estado_calidad,
            venta_id,
            linea_id,
            fecha,
            cliente_id,
            producto_id,
            sucursal_id,
            cantidad,
            precio_unitario,
            descuento_pct
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (venta_id,linea_id)
        DO UPDATE SET
            fecha = EXCLUDED.fecha,
            cliente_id = EXCLUDED.cliente_id,
            producto_id = EXCLUDED.producto_id,
            sucursal_id = EXCLUDED.sucursal_id,
            cantidad = EXCLUDED.cantidad,
            precio_unitario = EXCLUDED.precio_unitario,
            descuento_pct = EXCLUDED.descuento_pct
        WHERE ROW(
            raw.ventas.fecha,
            raw.ventas.cliente_id,
            raw.ventas.producto_id,
            raw.ventas.sucursal_id,
            raw.ventas.cantidad,
            raw.ventas.precio_unitario,
            raw.ventas.descuento_pct
        ) IS DISTINCT FROM ROW (
            EXCLUDED.fecha,
            EXCLUDED.cliente_id,
            EXCLUDED.producto_id,
            EXCLUDED.sucursal_id,
            EXCLUDED.cantidad,
            EXCLUDED.precio_unitario,
            EXCLUDED.descuento_pct
        )
        """

    with conexion.cursor() as cursor:
        for fila in df_aptos.itertuples(index=False):
            valores = (
                int(fila.source_raw_number),
                fila.estado_calidad,
                fila.venta_id,
                fila.linea_id,
                fila.fecha.date(),
                fila.cliente_id,
                fila.producto_id,
                fila.sucursal_id,
                int(fila.cantidad),
                float(fila.precio_unitario),
                int(fila.descuento_pct),
            )

            cursor.execute(sql_upsert, valores)
            afectados += cursor.rowcount
            sin_cambios += 1 - cursor.rowcount

    return {"afectados": afectados, "sin_cambios": sin_cambios}


def cargar_ventas_problemas(df_problemas, conexion, archivo_origen, hash_archivo):
    """Guarda evidencia original de rechazados o revision"""

    sql = """
            INSERT INTO raw.ventas_problemas(source_raw_number, motivos_calidad, tiene_problemas, 
            estado_calidad, venta_id, linea_id, fecha, cliente_id, producto_id, sucursal_id, 
            cantidad, precio_unitario, descuento_pct, archivo_origen, hash_archivo)
            VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (hash_archivo, source_raw_number)
            DO NOTHING
          """

    registros_insertados = 0

    with conexion.cursor() as cursor:
        for fila in df_problemas.itertuples(index=False):
            valores = (
                int(fila.source_raw_number),
                fila.motivos_calidad,
                bool(fila.tiene_problemas),
                fila.estado_calidad,
                fila.venta_id,
                fila.linea_id,
                fila.fecha,
                fila.cliente_id,
                fila.producto_id,
                fila.sucursal_id,
                fila.cantidad,
                fila.precio_unitario,
                fila.descuento_pct,
                archivo_origen,
                hash_archivo,
            )
            cursor.execute(sql, valores)
            registros_insertados += cursor.rowcount

    return registros_insertados
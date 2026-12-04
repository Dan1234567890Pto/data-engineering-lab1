WITH origen AS (
    SELECT *
    FROM {{ source('raw', 'ventas') }}
),

estandarizado AS (
    SELECT
        venta_id,
        linea_id,
        fecha,
        NULLIF(cliente_id, '') AS cliente_id,
        product_id,
        sucursal_id,
        cantidad,
        precio_unitario,
        descuento_pct
    FROM origen
)

SELECT *
FROM estandarizado
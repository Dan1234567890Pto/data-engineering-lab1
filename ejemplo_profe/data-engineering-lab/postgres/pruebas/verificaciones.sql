SELECT * FROM raw.ventas;

SELECT * FROM raw.ventas_problemas;

SELECT 'APTO' AS estado, COUNT(*) AS Total FROM raw.ventas
UNION
SELECT estado_calidad, COUNT(*) AS TOTAL
FROM raw.ventas_problemas
GROUP BY estado_calidad;

ALTER TABLE raw.ventas DROP CONSTRAINT uq_raw_ventas_clave;

truncate table raw.ventas_problemas;
truncate table raw.ventas;

ALTER TABLE raw.ventas
ADD CONSTRAINT uq_raw_ventas_clave
UNIQUE (venta_id, linea_id)

SELECT venta_id, linea_id, COUNT(*) AS repetidos
FROM raw.ventas
GROUP BY venta_id, linea_id
HAVING COUNT(*) > 1;
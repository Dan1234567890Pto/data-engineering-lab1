-- Verificaciones de persistencia DE-06: Caso 16, Motor Repuestos.
-- Consultas de solo lectura para las tablas definidas en postgres/init.

-- 1. Conteo total de filas en tablas aptas y de problemas.
SELECT 'clientes' AS tabla, COUNT(*) AS total FROM raw.clientes
UNION ALL
SELECT 'clientes_problemas', COUNT(*) FROM raw.clientes_problemas
UNION ALL
SELECT 'productos', COUNT(*) FROM raw.productos
UNION ALL
SELECT 'productos_problemas', COUNT(*) FROM raw.productos_problemas
UNION ALL
SELECT 'campanas', COUNT(*) FROM raw.campanas
UNION ALL
SELECT 'campanas_problemas', COUNT(*) FROM raw.campanas_problemas
UNION ALL
SELECT 'operaciones', COUNT(*) FROM raw.operaciones
UNION ALL
SELECT 'operaciones_problemas', COUNT(*) FROM raw.operaciones_problemas
UNION ALL
SELECT 'trafico_web', COUNT(*) FROM raw.trafico_web
UNION ALL
SELECT 'trafico_web_problemas', COUNT(*) FROM raw.trafico_web_problemas
ORDER BY tabla;

-- 2. Conteo de registros aptos y distribución de estados en tablas de problemas.
SELECT 'clientes' AS entidad, 'APTO' AS estado_calidad, COUNT(*) AS total
FROM raw.clientes
UNION ALL
SELECT 'clientes', estado_calidad, COUNT(*)
FROM raw.clientes_problemas
GROUP BY estado_calidad
UNION ALL
SELECT 'productos', 'APTO', COUNT(*) FROM raw.productos
UNION ALL
SELECT 'productos', estado_calidad, COUNT(*)
FROM raw.productos_problemas
GROUP BY estado_calidad
UNION ALL
SELECT 'campanas', 'APTO', COUNT(*) FROM raw.campanas
UNION ALL
SELECT 'campanas', estado_calidad, COUNT(*)
FROM raw.campanas_problemas
GROUP BY estado_calidad
UNION ALL
SELECT 'operaciones', 'APTO', COUNT(*) FROM raw.operaciones
UNION ALL
SELECT 'operaciones', estado_calidad, COUNT(*)
FROM raw.operaciones_problemas
GROUP BY estado_calidad
UNION ALL
SELECT 'trafico_web', 'APTO', COUNT(*) FROM raw.trafico_web
UNION ALL
SELECT 'trafico_web', estado_calidad, COUNT(*)
FROM raw.trafico_web_problemas
GROUP BY estado_calidad
ORDER BY entidad, estado_calidad;

-- 3. Buscar claves de negocio duplicadas en las tablas aptas.
-- Cada consulta debe devolver cero filas.
SELECT id_cliente, COUNT(*) AS repetidos
FROM raw.clientes
GROUP BY id_cliente
HAVING COUNT(*) > 1;

SELECT id_producto, COUNT(*) AS repetidos
FROM raw.productos
GROUP BY id_producto
HAVING COUNT(*) > 1;

SELECT id_campana, COUNT(*) AS repetidos
FROM raw.campanas
GROUP BY id_campana
HAVING COUNT(*) > 1;

SELECT id_operacion, COUNT(*) AS repetidos
FROM raw.operaciones
GROUP BY id_operacion
HAVING COUNT(*) > 1;

SELECT
    periodo,
    id_campana,
    canal,
    dispositivo,
    grupo_edad,
    genero,
    COUNT(*) AS repetidos
FROM raw.trafico_web
GROUP BY periodo, id_campana, canal, dispositivo, grupo_edad, genero
HAVING COUNT(*) > 1;

-- 4. Buscar claves de carga duplicadas en las tablas de problemas.
-- El DDL establece UNIQUE (hash_archivo, source_row_number) en cada tabla.
SELECT 'clientes_problemas' AS tabla, hash_archivo, source_row_number, COUNT(*) AS repetidos
FROM raw.clientes_problemas
GROUP BY hash_archivo, source_row_number
HAVING COUNT(*) > 1
UNION ALL
SELECT 'productos_problemas', hash_archivo, source_row_number, COUNT(*)
FROM raw.productos_problemas
GROUP BY hash_archivo, source_row_number
HAVING COUNT(*) > 1
UNION ALL
SELECT 'campanas_problemas', hash_archivo, source_row_number, COUNT(*)
FROM raw.campanas_problemas
GROUP BY hash_archivo, source_row_number
HAVING COUNT(*) > 1
UNION ALL
SELECT 'operaciones_problemas', hash_archivo, source_row_number, COUNT(*)
FROM raw.operaciones_problemas
GROUP BY hash_archivo, source_row_number
HAVING COUNT(*) > 1
UNION ALL
SELECT 'trafico_web_problemas', hash_archivo, source_row_number, COUNT(*)
FROM raw.trafico_web_problemas
GROUP BY hash_archivo, source_row_number
HAVING COUNT(*) > 1;

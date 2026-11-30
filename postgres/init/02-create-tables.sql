-- DATA ENGINEERING LAB — DE-06: CASO 16 MOTOR REPUESTOS
CREATE SCHEMA IF NOT EXISTS raw;

-- 1. CLIENTES
CREATE TABLE IF NOT EXISTS raw.clientes (
    id BIGSERIAL PRIMARY KEY,
    id_cliente INTEGER NOT NULL,
    grupo_edad VARCHAR(30) NOT NULL,
    genero VARCHAR(30) NOT NULL,
    zona VARCHAR(50) NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_clientes UNIQUE (id_cliente)
);

CREATE TABLE IF NOT EXISTS raw.clientes_problemas (
    id BIGSERIAL PRIMARY KEY,
    estado_calidad VARCHAR(20) NOT NULL,
    id_cliente_raw TEXT,
    grupo_edad_raw TEXT,
    genero_raw TEXT,
    zona_raw TEXT,
    motivos_calidad TEXT NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    source_row_number INTEGER NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_clientes_prob UNIQUE (hash_archivo, source_row_number)
);

-- 2. PRODUCTOS
CREATE TABLE IF NOT EXISTS raw.productos (
    id BIGSERIAL PRIMARY KEY,
    id_producto INTEGER NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    categoria VARCHAR(80) NOT NULL,
    precio_base NUMERIC(12, 2) NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_productos UNIQUE (id_producto)
);

CREATE TABLE IF NOT EXISTS raw.productos_problemas (
    id BIGSERIAL PRIMARY KEY,
    estado_calidad VARCHAR(20) NOT NULL,
    id_producto_raw TEXT,
    nombre_raw TEXT,
    categoria_raw TEXT,
    precio_base_raw TEXT,
    motivos_calidad TEXT NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    source_row_number INTEGER NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_productos_prob UNIQUE (hash_archivo, source_row_number)
);

-- 3. CAMPAÑAS
CREATE TABLE IF NOT EXISTS raw.campanas (
    id BIGSERIAL PRIMARY KEY,
    id_campana VARCHAR(50) NOT NULL,
    periodo VARCHAR(7) NOT NULL,
    canal VARCHAR(50) NOT NULL,
    inversion NUMERIC(12, 2) NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_campanas UNIQUE (id_campana)
);

CREATE TABLE IF NOT EXISTS raw.campanas_problemas (
    id BIGSERIAL PRIMARY KEY,
    estado_calidad VARCHAR(20) NOT NULL,
    id_campana_raw TEXT,
    periodo_raw TEXT,
    canal_raw TEXT,
    inversion_raw TEXT,
    motivos_calidad TEXT NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    source_row_number INTEGER NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_campanas_prob UNIQUE (hash_archivo, source_row_number)
);

-- 4. OPERACIONES (VENTAS)
CREATE TABLE IF NOT EXISTS raw.operaciones (
    id BIGSERIAL PRIMARY KEY,
    id_operacion INTEGER NOT NULL,
    fecha DATE NOT NULL,
    id_cliente INTEGER NOT NULL,
    id_producto INTEGER NOT NULL,
    cantidad INTEGER NOT NULL,
    precio_unitario NUMERIC(12, 2) NOT NULL,
    descuento_pct NUMERIC(6, 4) NOT NULL,
    ingreso_neto NUMERIC(12, 2) NOT NULL,
    costo_directo NUMERIC(12, 2) NOT NULL,
    canal VARCHAR(50) NOT NULL,
    dispositivo VARCHAR(50) NOT NULL,
    id_campana VARCHAR(50) NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_operaciones UNIQUE (id_operacion)
);

CREATE TABLE IF NOT EXISTS raw.operaciones_problemas (
    id BIGSERIAL PRIMARY KEY,
    estado_calidad VARCHAR(20) NOT NULL,
    id_operacion_raw TEXT,
    fecha_raw TEXT,
    id_cliente_raw TEXT,
    id_producto_raw TEXT,
    cantidad_raw TEXT,
    precio_unitario_raw TEXT,
    descuento_pct_raw TEXT,
    ingreso_neto_raw TEXT,
    costo_directo_raw TEXT,
    canal_raw TEXT,
    dispositivo_raw TEXT,
    id_campana_raw TEXT,
    motivos_calidad TEXT NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    source_row_number INTEGER NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_operaciones_prob UNIQUE (hash_archivo, source_row_number)
);

-- 5. TRÁFICO WEB
CREATE TABLE IF NOT EXISTS raw.trafico_web (
    id BIGSERIAL PRIMARY KEY,
    periodo VARCHAR(7) NOT NULL,
    id_campana VARCHAR(50) NOT NULL,
    canal VARCHAR(50) NOT NULL,
    dispositivo VARCHAR(50) NOT NULL,
    grupo_edad VARCHAR(30) NOT NULL,
    genero VARCHAR(30) NOT NULL,
    sesiones INTEGER NOT NULL,
    sesiones_con_compra INTEGER NOT NULL,
    sesiones_rebote INTEGER NOT NULL,
    duracion_total_seg INTEGER NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_trafico_web UNIQUE (periodo, id_campana, canal, dispositivo, grupo_edad, genero)
);

CREATE TABLE IF NOT EXISTS raw.trafico_web_problemas (
    id BIGSERIAL PRIMARY KEY,
    estado_calidad VARCHAR(20) NOT NULL,
    periodo_raw TEXT,
    id_campana_raw TEXT,
    canal_raw TEXT,
    dispositivo_raw TEXT,
    grupo_edad_raw TEXT,
    genero_raw TEXT,
    sesiones_raw TEXT,
    sesiones_con_compra_raw TEXT,
    sesiones_rebote_raw TEXT,
    duracion_total_seg_raw TEXT,
    motivos_calidad TEXT NOT NULL,
    archivo_origen VARCHAR(255) NOT NULL,
    hash_archivo CHAR(64) NOT NULL,
    source_row_number INTEGER NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_raw_trafico_web_prob UNIQUE (hash_archivo, source_row_number)
);


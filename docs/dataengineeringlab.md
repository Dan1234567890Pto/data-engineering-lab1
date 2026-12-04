# Data Engineering Lab — DE-06: Caso 16, Motor Repuestos

## Alcance implementado

El proyecto prepara y carga datos del caso Motor Repuestos usando cinco fuentes CSV: clientes, productos, campañas, operaciones y tráfico web. La extracción valida contratos de columnas; las transformaciones aplican reglas de calidad, validan referencias entre entidades y separan los registros aptos de los que requieren rechazo o revisión.

### Flujo Python

- `src/main.py` ejecuta la preparación CSV. Lee las fuentes de `data/incoming/`, genera archivos válidos en `data/processed/`, registros rechazados en `data/rejected/` y el reporte `docs/control_calidad.csv`.
- `src/main_postgres.py` implementa la carga DE-06. Calcula el SHA-256 de cada archivo, clasifica filas como `APTO`, `RECHAZADO` o `REVISION` y persiste las salidas en PostgreSQL. Admite `FULL` y `APPEND`.
- `src/contracts/` define los contratos de las cinco entidades; `src/extract/csv_extractor.py` realiza la lectura estructural de CSV.
- `src/transform/csv_quality.py` contiene las validaciones del pipeline de preparación; `src/transform/motor_repuestos_quality.py` contiene tipado, diagnóstico, política de calidad y clasificación para la carga DE-06.
- `src/db/postgres_conn.py` gestiona la conexión y `src/load/postgres_loader.py` centraliza la persistencia.
- `src/config/logging_config.py` configura el registro de la ejecución.

Ejecución desde la raíz del proyecto:

```text
python -m src.main
python -m src.main_postgres --modo FULL
python -m src.main_postgres --modo APPEND
```

## Persistencia y bases de datos

- `postgres/init/01-create-schemas.sql` inicializa los esquemas PostgreSQL `raw`, `stage`, `warehouse` y `marts`.
- `postgres/init/02-create-tables.sql` define en `raw` las tablas `clientes`, `productos`, `campanas`, `operaciones` y `trafico_web`, además de sus respectivas tablas `_problemas`.
- `postgres/pruebas/verificaciones.sql` contiene consultas de solo lectura para revisar conteos, estados de calidad y claves duplicadas de esas tablas.
- `sqlserver/init/` contiene scripts de inicialización y carga de las tablas fuente de SQL Server. El pipeline Python descrito aquí consume exportaciones CSV; no realiza una extracción directa desde SQL Server.

Este documento describe la implementación presente del caso. No presupone integraciones implementadas con dbt, Airflow o herramientas de visualización.

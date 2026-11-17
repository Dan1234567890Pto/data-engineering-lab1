### Para `notas.md`

```markdown
# Notas Técnicas y Bitácora de Validación — Caso 16: Motor Repuestos

## 1. Arquitectura y Decisiones Técnicas

* **Extracción desacoplada (`src/extract/csv_extractor.py`):** Implementada con la librería estándar (`csv.DictReader` y `pathlib.Path`) en codificación `utf-8-sig`. Si un archivo incumple el contrato estructural, el error se captura en el orquestador, se registra en `logs/pipeline.log` y se reporta en `docs/control_calidad.csv` sin detener la evaluación del resto de fuentes.
* **Inmutabilidad de registros rechazados (`src/transform/csv_quality.py`):** Antes de convertir tipos o normalizar cadenas en Pandas, se conserva una copia íntegra (`df_raw`) con los valores originales. Cuando una fila falla una o más validaciones, se exporta desde `df_raw` hacia `data/rejected/` anexando la columna `_rejection_reason` con todos los motivos acumulados separados por `; `.
* **Orden de dependencias en `src/main.py`:** Se procesan primero `clientes_sql_export.csv`, `productos_sql_export.csv` y `campanas.csv`. Solo los identificadores que superan todas las reglas de catálogo pasan al conjunto de referencia utilizado para validar `operaciones_sql_export.csv` y `trafico_web.csv`.

## 2. Resultados de la Ejecución Real (`data/incoming/`)

Ejecución realizada con `python -m src.main` sobre las fuentes originales del caso:

| Archivo fuente | Extraídos | Válidos | Rechazados | Conciliación | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `clientes_sql_export.csv` | 180 | 180 | 0 | `180 = 180 + 0` | OK |
| `productos_sql_export.csv` | 12 | 12 | 0 | `12 = 12 + 0` | OK |
| `campanas.csv` | 18 | 18 | 0 | `18 = 18 + 0` | OK |
| `operaciones_sql_export.csv` | 1,200 | 1,200 | 0 | `1200 = 1200 + 0` | OK |
| `trafico_web.csv` | 486 | 486 | 0 | `486 = 486 + 0` | OK |

## 3. Evidencia de Pruebas Controladas (`pruebas/run_controller_tests.py`)

Las cuatro pruebas se ejecutaron sobre copias temporales en `data/temp/` (eliminadas automáticamente al finalizar), manteniendo intacto `data/incoming/`:

### Prueba A — Contrato estructural
* **Modificaciones aplicadas:** Se eliminó `zona` en `clientes_sql_export.csv`, se añadió `columna_extra` en `productos_sql_export.csv` y se duplicó `canal` en `campanas.csv`.
* **Resultado observado:**
  * `clientes_sql_export.csv` rechazado por `Columnas faltantes: ['zona']`.
  * `productos_sql_export.csv` rechazado por `Columnas inesperadas: ['columna_extra']`.
  * `campanas.csv` rechazado por `Columnas duplicadas: ['canal']`.
  * Al no haber catálogos válidos, `operaciones_sql_export.csv` (1,200 filas) y `trafico_web.csv` (486 filas) fueron rechazados íntegramente por ausencia de referencias válidas.

### Prueba B — Tipos de datos y valores imposibles
* **Modificaciones aplicadas:** En `operaciones_sql_export.csv` se inyectaron `cantidad = 0`, `fecha = 2026-02-30`, `descuento_pct = 1.5` y `precio_unitario = 'ABC'`. En `trafico_web.csv` se fijó `sesiones = 10` con `sesiones_con_compra = 15`.
* **Resultado observado:**
  * `operaciones_sql_export.csv`: 1,196 válidos y 4 rechazados con sus motivos específicos (`cantidad debe ser mayor que 0`, `fecha inválida (esperado AAAA-MM-DD)`, `descuento_pct fuera de rango [0, 1]`, `precio_unitario no convertible a número`).
  * `trafico_web.csv`: 485 válidos y 1 rechazado (`sesiones_con_compra supera sesiones; sesiones_rebote supera sesiones`).

### Prueba C — Integridad referencial e incoherencia entre archivos
* **Modificaciones aplicadas:** En `operaciones_sql_export.csv` se asignó `id_cliente = 999999` con fecha incoherente respecto a su campaña digital en una fila, y en una venta `directo` se modificó `dispositivo = 'mobile'` e `id_campana = 'CAMP_INVALIDA'`.
* **Resultado observado:**
  * `operaciones_sql_export.csv`: 1,198 válidos y 2 rechazados detectando ambos fallos de referencia y coherencia de negocio.

### Prueba D — Duplicados exactos vs. duplicados en conflicto
* **Modificaciones aplicadas:** Sobre `clientes_sql_export.csv` (180 filas) se añadió 1 copia exacta de la fila 0 y 1 registro duplicado en `id_cliente` de la fila 1 pero con distinta `zona` (`ZONA_CONFLICTO_TEST`), sumando 182 registros.
* **Resultado observado:**
  * `clientes_sql_export.csv`: 179 válidos y 3 rechazados (1 copia exacta rechazada conservando la primera ocurrencia, y 2 registros rechazados por conflicto de clave con datos distintos).
  * `operaciones_sql_export.csv`: 1,193 válidos y 7 rechazados en cascada por `id_cliente sin referencia válida en clientes` al haberse invalidado el cliente en conflicto.
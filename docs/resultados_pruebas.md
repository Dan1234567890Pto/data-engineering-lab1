# Resultados de Validación y Pruebas Controladas — Caso 16: Motor Repuestos

## 1. Ejecución sobre Archivos Originales (`data/incoming/`)

| Archivo fuente | Extraídos | Válidos | Rechazados | Conciliación | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `clientes_sql_export.csv` | 180 | 180 | 0 | `180 = 180 + 0` | OK |
| `productos_sql_export.csv` | 12 | 12 | 0 | `12 = 12 + 0` | OK |
| `campanas.csv` | 18 | 18 | 0 | `18 = 18 + 0` | OK |
| `operaciones_sql_export.csv` | 1,200 | 1,200 | 0 | `1200 = 1200 + 0` | OK |
| `trafico_web.csv` | 486 | 486 | 0 | `486 = 486 + 0` | OK |

## 2. Pruebas Controladas (`python -m pruebas.run_controller_tests`)

* **Prueba A — Contrato estructural:**
  * `clientes_sql_export.csv` (sin columna `zona`) $\rightarrow$ rechazado por `Columnas faltantes: ['zona']`.
  * `productos_sql_export.csv` (con `columna_extra`) $\rightarrow$ rechazado por `Columnas inesperadas: ['columna_extra']`.
  * `campanas.csv` (con encabezado `canal` duplicado) $\rightarrow$ rechazado por `Columnas duplicadas: ['canal']`.
  * Al no existir catálogos válidos, los 1,200 registros de operaciones y 486 de tráfico web fueron rechazados por falta de referencia válida.

* **Prueba B — Tipos de datos y valores imposibles:**
  * `operaciones_sql_export.csv`: 1,196 válidos y 4 rechazados (`cantidad = 0`, `fecha = 2026-02-30`, `descuento_pct = 1.5`, `precio_unitario = 'ABC'`).
  * `trafico_web.csv`: 485 válidos y 1 rechazado (`sesiones_con_compra` y `sesiones_rebote` mayores que `sesiones`).

* **Prueba C — Integridad referencial e incoherencia:**
  * `operaciones_sql_export.csv`: 1,198 válidos y 2 rechazados (1 por `id_cliente = 999999` e incoherencia de periodo en campaña digital; 1 por venta `directo` con dispositivo `'mobile'` y campaña `'CAMP_INVALIDA'`).

* **Prueba D — Duplicados exactos vs. duplicados en conflicto:**
  * `clientes_sql_export.csv` (182 filas): 179 válidos y 3 rechazados (1 copia exacta rechazada conservando el original, y 2 filas rechazadas por conflicto de `id_cliente` con distinta `zona`).
  * `operaciones_sql_export.csv`: 1,193 válidos y 7 rechazados en cascada al invalidarse el cliente en conflicto.
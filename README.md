# data-engineering-lab1

This repository contain the laboratory of the class Bussines Inteligence

# Pipeline de Extracción, Preparación y Calidad CSV — Caso 16: Motor Repuestos

Proyecto de Ingeniería de Datos que implementa un pipeline reproducible de extracción, validación estructural, inyección de metadatos de origen y control de calidad con Pandas para las cinco fuentes CSV de **Motor Repuestos**.

## 1. Estructura del Proyecto

```text
data-engineering-lab/
├── data/
│   ├── incoming/                  # Archivos CSV originales (inmutables)
│   ├── processed/                 # Registros válidos y limpios listos para carga
│   └── rejected/                  # Registros rechazados con valores originales y motivo
├── docs/
│   └── control_calidad.csv        # Reporte tabular de reglas evaluadas e incidencias
├── logs/
│   └── pipeline.log               # Bitácora detallada de ejecución y conciliación
├── pruebas/
│   └── run_controller_tests.py    # Pruebas controladas A, B, C y D sobre copias temporales
├── src/
│   ├── config/
│   │   └── logging_config.py
│   ├── contracts/
│   │   ├── campanas_contract.py
│   │   ├── clientes_contract.py
│   │   ├── operaciones_contract.py
│   │   ├── productos_contract.py
│   │   └── trafico_web_contract.py
│   ├── extract/
│   │   └── csv_extractor.py       # Extractor en Python puro con validación de contrato
│   ├── transform/
│   │   └── csv_quality.py         # Metadatos y reglas de calidad en Pandas
│   └── main.py                    # Orquestador secuencial del pipeline
├── requirements.txt
├── README.md
└── notas.md
```

## 2. Configuración del Entorno Virtual (Windows / PowerShell)

Crear el entorno virtual en la raíz del repositorio:

```powershell
python -m venv .venv
```

Activar el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instalar las dependencias declaradas:

```powershell
pip install -r requirements.txt
```

## 3. Ejecución del Pipeline y Pruebas

### Ejecución principal

Desde la raíz del proyecto con el entorno virtual `(.venv)` activo:

```powershell
python -m src.main
```

### Ejecución de pruebas controladas (A, B, C y D)

Ejecuta los escenarios de fallo sobre copias temporales aisladas en `data/temp/` y restaura al finalizar la corrida limpia sobre `data/incoming/`:

```powershell
python -m pruebas.run_controller_tests
```

## 4. Entradas, Salidas y Evidencia

### Entradas (`data/incoming/`)

- `clientes_sql_export.csv`
- `productos_sql_export.csv`
- `campanas.csv`
- `operaciones_sql_export.csv`
- `trafico_web.csv`

### Salidas válidas (`data/processed/`)

- `clientes_validos.csv`
- `productos_validos.csv`
- `campanas_validas.csv`
- `operaciones_validas.csv`
- `trafico_web_valido.csv`

### Salidas rechazadas (`data/rejected/`)

- `clientes_rechazados.csv`
- `productos_rechazados.csv`
- `campanas_rechazadas.csv`
- `operaciones_rechazadas.csv`
- `trafico_web_rechazado.csv`

### Formato de exportación

- **Codificación:** `utf-8-sig`.
- **Separador:** coma (`,`).
- **Separador decimal:** punto (`.`).
- **Índice:** sin columna de índice.

### Auditoría y logs

Los archivos de auditoría y seguimiento se encuentran en:

- `logs/pipeline.log`
- `docs/control_calidad.csv`

## 5. Resumen de Reglas de Calidad Implementadas

### 5.1. Contrato estructural estricto

Antes de construir un DataFrame, el extractor verifica que existan exactamente las columnas requeridas, sin faltantes, sin columnas extra y sin encabezados duplicados.

### 5.2. Metadatos de trazabilidad

Se añaden los siguientes metadatos:

- `_source_file`: nombre del archivo de origen.
- `_source_record_number`: número ordinal del registro, iniciando en 1 y sin contar el encabezado.
- `_extracted_at`: marca temporal UTC en formato ISO 8601, única por ejecución.

### 5.3. Tipos de datos y rangos válidos

- **Claves enteras obligatorias:** `id_cliente`, `id_producto` e `id_operacion`.
- **Fechas:** formato estricto `AAAA-MM-DD`.
- **Periodos:** formato `AAAA-MM`.
- **Importes e inversión:** valores numéricos no negativos (`>= 0`).
- **Cantidad:** número entero positivo (`> 0`).
- **Descuento:** `descuento_pct` dentro del intervalo `[0, 1]`.
- **Conteos de tráfico:** valores enteros mayores o iguales a cero (`>= 0`).
- **Coherencia del tráfico:**
  - `sesiones_con_compra <= sesiones`.
  - `sesiones_rebote <= sesiones`.

### 5.4. Normalización controlada

Se realiza la limpieza de espacios externos y conversión a minúsculas en los campos:

- `canal`.
- `dispositivo`.

Se mantienen intactos los siguientes campos:

- `id_campana`.
- `grupo_edad`.
- `genero`.

### 5.5. Integridad referencial y coherencia entre fuentes

**Validación secuencial:**

Primero se procesan los catálogos:

1. Clientes.
2. Productos.
3. Campañas.

Posteriormente se procesan las tablas de hechos:

4. Operaciones.
5. Tráfico web.

**Reglas de coherencia:**

- Las operaciones con `canal == 'directo'` exigen:
  - `dispositivo == 'no aplica'`.
  - `id_campana == 'SIN_CAMPANA'`.

- Las operaciones digitales y el tráfico web deben:
  - Referenciar una campaña válida.
  - Coincidir con el canal de la campaña.
  - Coincidir con el periodo de la campaña en formato `AAAA-MM`.

### 5.6. Gestión de duplicados

**Copia exacta:**

Se conserva el primer registro y se rechazan las copias posteriores.

**Conflicto de clave:**

Si dos o más registros comparten una clave primaria o compuesta, pero difieren en sus atributos de negocio, se rechazan todos los registros involucrados.

### 5.7. Conciliación

Para cada fuente se verifica la siguiente igualdad:

```text
extraidos == validos + rechazados
```

Esto garantiza que todos los registros extraídos tengan un resultado identificado dentro del proceso de calidad de datos.

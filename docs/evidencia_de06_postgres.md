# Evidencia DE-06 — Carga PostgreSQL (Caso 16: Motor Repuestos)
    tabla    | count 
-------------+-------
 clientes    |   180
 productos   |    12
 campanas    |    18
 operaciones |  1200
 trafico_web |   486
(5 rows)

commit d273647519df093a73ffe6c2ee24f0e19d90a814
Author: Oscar Mendoza <23301780@uttt.edu.mx>
Date:   Mon Nov 30 01:58:13 2026 -0600

    DE-06: Carga transaccional FULL y APPEND en PostgreSQL - Caso 16 Motor Repuestos

 postgres/init/02-create-tables.sql       | 171 +++++++++++++++++++
 requirements.txt                         | Bin 140 -> 316 bytes
 src/db/__init__.py                       |   0
 src/db/postgres_conn.py                  |  54 ++++++
 src/load/postgres_loader.py              | 142 ++++++++++++++++
 src/main_postgres.py                     | 121 +++++++++++++
 src/transform/motor_repuestos_quality.py | 282 +++++++++++++++++++++++++++++++
 7 files changed, 770 insertions(+)

commit 54f928aa6f5cc09509a3c447347a72c5b5e1f26f
Author: Oscar Mendoza <23301780@uttt.edu.mx>
Date:   Mon Nov 16 18:13:16 2026 -0600

    Incluir control_calidad.csv y evidencia Git en docs

 docs/control_calidad.csv | 32 +++++++++++++++++++++
 docs/evidencia_git.md    | 74 ++++++++++++++++++++++++++++++++++++++++++++++++
 2 files changed, 106 insertions(+)

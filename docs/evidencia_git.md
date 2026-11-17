  feature-source-data
* feature/actividad-2-preparacion-csv
  feature/python-ingestion
  main
  remotes/origin/HEAD -> origin/main
  remotes/origin/feature/docker-infra
  remotes/origin/main
On branch feature/actividad-2-preparacion-csv
Untracked files:
  (use "git add <file>..." to include in what will be committed)
	docs/control_calidad.csv

nothing added to commit but untracked files present (use "git add" to track)
commit cf95575c967cb4dcda004fe13cbf05ebeac5b7b1
Author: Oscar Mendoza <23301780@uttt.edu.mx>
Date:   Mon Nov 16 18:07:32 2026 -0600

    Actividad 2: Pipeline de preparacion y validacion CSV - Caso 16 Motor Repuestos

 docs/control_calidad.csv   | 32 --------------------------------
 docs/dataengineeringlab.md | 14 --------------
 docs/evidencia_git.md      |  0
 docs/git-workflow.md       |  5 -----
 docs/notas.md              | 13 -------------
 docs/resultados_pruebas.md | 30 ++++++++++++++++++++++++++++++
 6 files changed, 30 insertions(+), 64 deletions(-)

commit 22c4716719725ccdee3c1ecf4584040b6ea60444
Author: Oscar Mendoza <23301780@uttt.edu.mx>
Date:   Mon Nov 16 18:02:31 2026 -0600

    Actividad 2: Pipeline de preparacion y validacion CSV - Caso 16 Motor Repuestos

 README.md                                          |  260 ++++-
 data/incoming/campanas.csv                         |   19 +
 data/incoming/clientes.xlsx                        |  Bin 11392 -> 0 bytes
 data/incoming/clientes_sql_export.csv              |  181 +++
 data/incoming/operaciones_sql_export.csv           | 1201 ++++++++++++++++++++
 data/incoming/productos_sql_export.csv             |   13 +
 data/incoming/trafico_web.csv                      |  487 ++++++++
 data/incoming/ventas.csv                           |   19 -
 docs/control_calidad.csv                           |   32 +
 docs/notas.md                                      |   13 +
 notas.md                                           |   56 +-
 pruebas/Referencias/csv_extractor_v1.py            |  118 ++
 pruebas/mainpruebas.py                             |  139 +++
 pruebas/run_controller_tests.py                    |  121 ++
 ...lumnas_daltantes_duplicadas_mesnaje_mejorado.py |  118 ++
 .../columnas_faltantes_duplicadas.py               |   59 +
 pruebas/validacion_columnas/sets.py                |   82 ++
 requirements.txt                                   |  Bin 0 -> 140 bytes
 src/config/__init__.py                             |    0
 src/config/logging_config.py                       |   33 +
 src/contracts/campanas_contract.py                 |   10 +
 src/contracts/clientes_contract.py                 |   10 +
 src/contracts/operaciones_contract.py              |   18 +
 src/contracts/productos_contract.py                |   10 +
 src/contracts/trafico_web_contract.py              |   16 +
 src/extract/__init__.py                            |    0
 src/extract/csv_extractor.py                       |   98 ++
 src/main.py                                        |  340 ++++++
 src/transform/__init__.py                          |    0
 src/transform/csv_quality.py                       |  517 +++++++++
 30 files changed, 3882 insertions(+), 88 deletions(-)

commit 6d549fbafdd65f4c6c44e58d4646d6a37cd0fb7e
Author: ÔÇ£Brandon_Uriel_CalixtoÔÇØ <ÔÇ£brandonurielcalixtog@gmail.comÔÇØ>
Date:   Tue Sep 29 19:29:01 2026 -0600

    feat: agregar fuentes de datos CSV y excel

 data/incoming/clientes.xlsx | Bin 0 -> 11392 bytes
 data/incoming/ventas.csv    |  19 +++++++++++++++++++
 2 files changed, 19 insertions(+)

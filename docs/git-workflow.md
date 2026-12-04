# Ramas y flujo de trabajo Git

## Estado de ramas documentado

Al redactar esta guía, la rama activa y el commit actual son:

```text
HEAD -> feature/de06-postgres-load
ebaeead Limpieza final de .gitignore y evidencia DE-06
```

Ramas locales visibles:

- `feature-source-data`
- `feature/actividad-2-preparacion-csv`
- `feature/de06-postgres-load` (activa)
- `feature/python-ingestion`
- `main`

Referencias remotas visibles:

- `origin/HEAD -> origin/main`
- `origin/main`
- `origin/feature/docker-infra`

Esta lista es una instantánea: consulta el estado vigente con `git branch --all` y la rama activa con `git branch --show-current`.

## Flujo recomendado

1. Antes de trabajar, revisa `git status --short` y confirma la rama con `git branch --show-current`.
2. Desarrolla cada cambio en una rama de trabajo `feature/<tema>`. La rama activa registrada para el trabajo DE-06 es `feature/de06-postgres-load`.
3. Mantén los cambios relacionados con el Caso 16: contratos y pipeline en `src/`, DDL en `postgres/init/` o `sqlserver/init/`, y documentación o verificaciones en sus carpetas correspondientes.
4. Revisa `git diff` y ejecuta las validaciones pertinentes antes de confirmar los cambios.
5. Integra la rama de trabajo con `main` mediante el proceso de revisión acordado para el repositorio; esta guía no presupone que las ramas listadas ya estén fusionadas entre sí.

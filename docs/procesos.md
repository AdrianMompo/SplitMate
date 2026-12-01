---
type: Proceso
title: Flujo de trabajo, integración continua y despliegue
description: Cómo se trabaja con ramas y pull requests, qué hace el CI y cómo llega un cambio a producción.
timestamp: 2026-11-30
---

# Procesos

El flujo está resumido en el [README](../README.md) (sección Flujo de trabajo y despliegue). Aquí se recoge lo que se puede comprobar en el repositorio.

## Flujo de trabajo (GitHub Flow)

- Una rama por cambio, con nombre `feature/<tema>` o `fix/<tema>`, y pull request hacia `main`. El historial de `main` tiene 25 commits de merge de pull request (PR #1 a #22, #31, #32 y #33).
- Las pruebas se ejecutan en local con `pytest` antes de subir la rama (README, sección Ejecutar las pruebas).
- Cada hito se etiqueta sobre el último commit de `main` del hito: `hito-1` (`cb1da7f`), `hito-2` (`5abcdd0`), `hito-3` (`bc3f256`) y `hito-4` (`d619976`). Las etiquetas `hito-1` y `hito-4` son anotadas; `hito-2` y `hito-3` son ligeras. Después de `hito-4` no hay más etiquetas.
- En el Sprint 2 las ramas siguen el mismo patrón: `feature/grupos-gastos`, `feature/novedades-grupos`, `fix/pruebas-fecha-fija`, `docs/okf-sprint1` y `feature/rediseno-ui`. El último commit de `main`, `9b45608`, no tiene commit de merge. Por verificar en la pestaña Pull requests si se integró con rebase o squash, o directamente.
- Por verificar: la pestaña Pull requests de GitHub muestra si cada PR pasó el CI antes de integrarse y si hubo revisiones.
- Los PR #26 y #29 contienen commits de otras cuentas y esos commits no están en `main`. Por verificar: su estado (abiertos, cerrados o integrados con otra estrategia) en la pestaña Pull requests.

Desviaciones del flujo: ver [sprint-1.md](sprint-1.md).

## Integración continua

Definida en `.github/workflows/ci.yml` (workflow `CI`, un solo trabajo `test` en `ubuntu-latest`):

- Se ejecuta en cada pull request y en cada push a `main`.
- Pasos: `actions/checkout@v4`, `actions/setup-python@v5` con Python 3.14, `pip install -r requirements.txt` y `pytest`.
- Las pruebas no tocan ninguna base de datos ni servicio externo reales: `tests/conftest.py` vacía las variables de conexión y los servicios externos se sustituyen por versiones simuladas (README). Son 465 pruebas (`pytest`, 2026-11-30).

Por verificar: historial de ejecuciones en la pestaña Actions (resultado de cada ejecución).

### Incidencia: pruebas que dependían de la fecha

Entre el 2026-11-17 y el 2026-11-30, 9 pruebas con MongoDB de `tests/test_tokens.py` y `tests/test_confirmacion.py` fallaban al ejecutarse. Usaban como "hoy" el 2026-11-16, el token de la prueba caducaba el 2026-11-17 y la base simulada, que aplica el índice de caducidad, lo borraba al leerlo. El PR #31 (commit `72bee6f`) cambia esa fecha por una muy posterior. Por verificar: si el CI se ejecutó en ese intervalo y con qué resultado.

## Despliegue continuo

- `Dockerfile` en la raíz: imagen `python:3.14-slim`, instala `requirements.txt`, copia `back/` y `front/` y arranca `uvicorn` en el puerto de la variable `PORT` (por defecto 8080).
- El README indica que Cloud Build despliega en Cloud Run cada cambio de `main`. En el repositorio no hay fichero de configuración de Cloud Build: el activador está en la consola de Google Cloud.
- Las variables de producción se configuran en el servicio de Cloud Run (README, sección Variables de entorno).
- Por verificar: activador de Cloud Build sobre `main`, último despliegue y que la URL pública del README responda.

## Mantenimiento de este bundle

Cada requisito nuevo debería actualizar en el mismo pull request que el código: [requisitos.md](requisitos.md) (estado y evidencia), [arquitectura.md](arquitectura.md) (endpoints y componentes), este archivo, `.env.example`, el README y [log.md](log.md). Si el requisito obliga a elegir algo, la decisión se escribe antes en [decisiones.md](decisiones.md). Las tareas del día a día siguen en el [tablero de DoneTonic](https://app.donetonic.com/workspaces/1/projects/1/backlog).

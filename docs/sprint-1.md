---
type: Sprint
title: Sprint 1
description: Un apartado por hito (objetivo, qué se hizo, PR, etiqueta y desviaciones) y la retrospectiva.
timestamp: 2026-11-30
---

# Sprint 1

Objetivo del sprint: estructura base de una aplicación tipo SaaS con gestión de usuarios, organizada en capas (README, primer párrafo). Los objetivos de cada hito siguen el apartado 10 de la especificación; Por verificar: el texto literal en el PDF de la especificación, que no estaba disponible al generar este bundle. Tareas del día a día: [tablero de DoneTonic](https://app.donetonic.com/workspaces/1/projects/1/backlog). Fecha límite del sprint: Por verificar (figura en el tablero).

Los commits por hito se han contado con `git rev-list --count --no-merges <etiqueta>` y son acumulados.

## Hito 1: esqueleto y backend

- **Objetivo:** esqueleto del proyecto y backend.
- **Qué se hizo:** estructura por capas y endpoint de salud (PR #1); CI (PR #2); Dockerfile y página mínima (PR #3); prueba de despliegue (PR #4); lógica de alta (PR #5), listado y comprobación de usuario activo (PR #6) y eliminación (PR #7); API REST de usuarios con errores HTTP (PR #8); README con ejecución y pruebas (PR #9).
- **PR y etiqueta:** PR #1 a #9. Etiqueta `hito-1` sobre `cb1da7f` (2026-10-10). 12 commits sin contar merges, incluidos los dos iniciales.
- **Desviaciones del flujo:**
  - Los commits `b0b4121` (inicial) y `206fddb` (README ampliado) entraron directamente en `main`, antes del PR #1. Ambos tienen como committer a GitHub, lo que apunta a que se hicieron desde la web. Por verificar en la pestaña Pull requests.
  - En los PR #6 y #7 hubo un conflicto que se resolvió en la rama (commit `6260f93`, "Resuelve conflictos con main") y el commit sobre listado y usuario activo aparece dos veces (`528fa8a` y `2cf4eba`).
  - La etiqueta `hito-1` es anotada y tiene fecha 2026-10-12, dos días posterior al commit que etiqueta; para entonces `main` ya incluía los PR #10 a #13, posteriores al Hito 1.

## Hito 2: frontend y sesión

- **Objetivo:** frontend y sesión.
- **Qué se hizo:** registro con contraseña hasheada con argon2 (PR #10); login, logout y consulta de sesión con sesiones en servidor (PR #11); rutas privadas protegidas (PR #12); frontend por capas servido desde el backend (PR #13).
- **PR y etiqueta:** PR #10 a #13. Etiqueta `hito-2` sobre `5abcdd0` (2026-10-11). 5 commits más (17 acumulados).
- **Desviaciones del flujo:** el PR #10 tiene dos commits con el mismo mensaje (`575975e` y `7f9a9c7`). La etiqueta `hito-2` es ligera: no guarda fecha ni mensaje propios.

## Hito 3: persistencia y roles

- **Objetivo:** persistencia y roles.
- **Qué se hizo:** persistencia en MongoDB y configuración por variables de entorno (PR #14); primer administrador por variables de entorno (PR #15); registro de actividad (PR #16); panel de administración y eliminación de la propia cuenta (PR #17).
- **PR y etiqueta:** PR #14 a #17, todos del 2026-10-12. Etiqueta `hito-3` sobre `bc3f256`. 4 commits más (21 acumulados).
- **Desviaciones del flujo:** la etiqueta `hito-3` es ligera, como `hito-2`. Los hitos 1 a 3 se integraron entre el 2026-10-06 y el 2026-10-12.

## Hito 4: servicios externos y cierre

- **Objetivo:** servicios externos y cierre.
- **Qué se hizo:** inicio de sesión con GitHub (PR #18); confirmación de cuenta por correo con Brevo (PR #19); manejo global de errores y README final (PR #20).
- **PR y etiqueta:** PR #18 a #20, del 2026-11-16. Etiqueta `hito-4` (anotada) sobre `d619976`. 3 commits más (24 acumulados).
- **Desviaciones del flujo:** `main` avanzó después de la etiqueta con trabajo fuera del alcance de la especificación: grupos, gastos y saldos (PR #21, 2026-11-16) y novedades en grupos (PR #22, 2026-11-17), más el arreglo de pruebas del PR #31 (2026-11-30). Son 5 commits más (29 acumulados). Entre el 2026-11-17 y el 2026-11-30 la suite tenía 9 pruebas que fallaban por la fecha (ver [procesos.md](procesos.md)). Si el Sprint 1 se evalúa con el último commit de `main` anterior a la fecha límite, ese commit incluye estos cambios (Por verificar: fecha límite).

## Retrospectiva

### Hechos

Cifras sobre `main` en `7378d09` (2026-11-30), cada una obtenida con un comando de git o de pytest:

- 29 commits sin contar merges; 23 pull requests integrados (PR #1 a #22 y #31); 4 etiquetas de hito.
- 430 pruebas en 23 archivos, todas en verde.
- 21 rutas definidas en la API y 13 variables de entorno en `.env.example` (ver [arquitectura.md](arquitectura.md)).
- Primer PR integrado el 2026-10-06; `hito-1` a `hito-3` entre el 2026-10-10 y el 2026-10-12; `hito-4` el 2026-11-16.
- Estado de los requisitos: todos hechos, con comprobaciones pendientes en producción (ver [requisitos.md](requisitos.md) y [sprint-2.md](sprint-2.md)).

### Qué funcionó

Escribir pruebas para comprobar que todo está en orden y no construir sobre terreno dudoso: si se construye sobre errores, todo se derrumba.

### Qué cambiaría

La planificación: los hitos 1 a 3 se cerraron entre el 10 y el 12 de octubre y el hito 4 cinco semanas después, el 16 de noviembre.

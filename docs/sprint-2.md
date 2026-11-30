---
type: Sprint
title: Sprint 2
description: Objetivo por definir, requisitos que pasan del Sprint 1 y comprobaciones pendientes.
timestamp: 2026-11-30
---

# Sprint 2

**Objetivo:** Por definir.

## Requisitos que pasan del Sprint 1

Ninguno: según [requisitos.md](requisitos.md), todos los requisitos del Sprint 1 están hechos. Las comprobaciones de la sección siguiente no son requisitos nuevos, pero deben confirmarse antes de dar el Sprint 1 por cerrado.

## Comprobaciones pendientes (Por verificar)

| Qué comprobar | Requisito | Dónde mirar |
|---|---|---|
| Que `CONFIRMAR_AUTOMATICAMENTE` no esté activada y que el correo de confirmación llegue en producción | RF-02 | Variables del servicio de Cloud Run y prueba de registro en la URL pública. |
| Que el inicio de sesión con GitHub funcione en producción | RF-04 | Prueba en la URL pública. |
| Que el administrador inicial exista en la base de producción | RF-10 | Inicio de sesión como administrador en la URL pública. |
| Que los datos persistan al desplegar una revisión nueva | RNF-01 | Registrar un usuario, forzar un despliegue e iniciar sesión otra vez. |
| Que la URL pública responda | RNF-05 | Abrir la URL del README. |
| Resultado de las ejecuciones del CI, también entre el 2026-11-17 y el 2026-11-30 | PRO-02 | Pestaña Actions de GitHub. |
| Que cada PR pasó el CI antes de integrarse, estado de los PR #26 y #29 y origen de los commits iniciales | PRO-01 | Pestaña Pull requests de GitHub. |
| Activador de Cloud Build sobre `main` y último despliegue | PRO-03 | Consola de Google Cloud. |
| Fecha límite del Sprint 1 y texto literal del apartado 10 de la especificación | Sprint | Tablero y PDF de la especificación. |

## Candidatos para el Sprint 2

Limitaciones que el [README](../README.md) reconoce en su sección Limitaciones conocidas. No son requisitos de la especificación del Sprint 1; sirven como punto de partida para definir el objetivo:

- Límite de intentos de inicio de sesión (hoy no existe).
- Protección anti-CSRF mediante token (hoy se apoya en `SameSite=Lax`).
- Renovación de la sesión (hoy dura 8 horas fijas).
- Dominio propio autenticado para el correo, para reducir los envíos a spam.
- Edición de gastos (hoy solo se pueden borrar y volver a crear).
- Un contrato en la lógica para los proveedores de OAuth (hoy `ProveedorGitHub` se importa directamente; ver [arquitectura.md](arquitectura.md)).

El objetivo y los requisitos nuevos se definirán cuando se reciba la especificación del Sprint 2.

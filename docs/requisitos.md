---
type: Requisitos
title: Estado de los requisitos del Sprint 1
description: Cada requisito de la especificación con su estado (hecho, parcial o pendiente) y la evidencia que lo respalda.
timestamp: 2026-11-30
---

# Requisitos del Sprint 1

Estado comparado con lo que pide la especificación, sobre `main` en el commit `9b45608`. Las 465 pruebas de `tests/` (24 archivos) pasan en esa versión (`pytest`, 2026-11-30). Lo construido después del hito 4 (Sprint 2) está en [sprint-2.md](sprint-2.md). No hay requisitos parciales ni pendientes (los que lo fueran pasarían a [sprint-2.md](sprint-2.md)). Lo que no se pudo comprobar desde el repositorio se marca `Por verificar` dentro de la evidencia y se recoge en [sprint-2.md](sprint-2.md).

Para la evidencia: PR y etiquetas están en [log.md](log.md); las rutas de la API, en [arquitectura.md](arquitectura.md).

## Arquitectura

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| ARQ-01 | Separación cliente-servidor y mismo origen | hecho | `back/main.py` monta `/front` y sirve `/`; `tests/test_front.py` (3 pruebas); PR #13. El cliente solo usa `front/com/clienteApi.js` para hablar con la API. |
| ARQ-02 | Capas del backend: API, lógica y datos | hecho | `back/api/`, `back/logica/`, `back/datos/` (más `back/externos/`); `tests/test_arquitectura.py` comprueba las fronteras (ver [arquitectura.md](arquitectura.md)). |
| ARQ-03 | Capas del frontend: presentación y comunicación | hecho | `front/gui/`, `front/controlador/`, `front/com/`; tres pruebas de `tests/test_arquitectura.py` comprueban que cada capa no invade a las otras. |

## Funcionales

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| RF-01 | Registro de usuario local | hecho | `POST /usuarios` (`back/api/usuarios.py`) llama a `ServicioUsuarios.registrar`; la cuenta queda pendiente y el rol enviado se ignora. Pruebas: `test_alta_crea_usuario_pendiente`, `test_alta_con_email_duplicado_falla` y `test_registrar_guarda_hash_y_no_la_contrasena` en `tests/test_usuarios.py`. PR #5 y PR #10. |
| RF-02 | Confirmación de cuenta por correo | hecho | `back/logica/confirmacion.py` genera el token (caduca a las 24 h, un solo uso, solo se guarda su hash); `back/externos/brevo.py` envía el correo; `POST /auth/confirmar` y `POST /auth/reenviar-confirmacion` en `back/api/confirmacion.py`. Pruebas con dobles del servicio de correo: `tests/test_confirmacion.py` (36), `tests/test_api_confirmacion.py` (10) y `tests/test_brevo.py` (11). PR #19. La cuenta pendiente no puede iniciar sesión: `test_login_con_cuenta_pendiente_devuelve_403` en `tests/test_api_auth.py`. Por verificar: que `CONFIRMAR_AUTOMATICAMENTE` no esté activada en las variables de Cloud Run (si lo estuviera, las cuentas se activarían sin correo y este requisito estaría pendiente en producción) y que el correo llegue en la URL pública. |
| RF-03 | Inicio de sesión local | hecho | `POST /auth/login` y `ServicioAuth.login` (`back/logica/auth.py`); mismo mensaje si falla el email o la contraseña. Pruebas en `tests/test_api_auth.py`: `test_login_correcto_devuelve_200_y_cookie_httponly`, `test_login_con_contrasena_incorrecta_devuelve_401`. PR #11. |
| RF-04 | Inicio de sesión con OAuth | hecho | Contrato `ProveedorOAuth` en `back/logica/oauth.py`, base común `back/externos/oauth2.py` y proveedores `back/externos/github.py` y `back/externos/google.py`. Un único flujo en `back/api/oauth.py` (`/auth/{proveedor}/login` y `/callback`, con `state` aleatorio en cookie de un solo uso y propia de cada proveedor); `ServicioUsuarios.acceso_externo` y `ServicioAuth.login_externo` en la lógica. Pruebas con dobles de GitHub y de Google: `tests/test_api_oauth.py` (32), `tests/test_github.py` (8), `tests/test_google.py` (15) y `tests/test_acceso_externo.py` (18). PR #18 (GitHub) y commit `9b45608` (contrato y Google). Por verificar: que las aplicaciones de OAuth de producción (GitHub y Google) funcionen en la URL pública. |
| RF-05 | Cierre de sesión | hecho | `POST /auth/logout` invalida la sesión en el servidor. Pruebas: `test_logout_cierra_la_sesion` y `test_un_token_robado_no_vale_tras_el_logout` en `tests/test_api_auth.py`. PR #11. |
| RF-06 | Mantenimiento de la sesión entre recargas | hecho | Cookie de sesión de 8 horas (`back/api/dependencias.py`); `GET /auth/sesion`, que el frontend consulta al cargar. Pruebas: `test_sesion_tras_login_devuelve_el_usuario` en `tests/test_api_auth.py` y la caducidad con reloj simulado en `tests/test_auth.py` (11). PR #11 y PR #13. |
| RF-07 | Listar usuarios (administrador) | hecho | `GET /usuarios`; `ServicioUsuarios.listar` exige rol de administrador. Pruebas en `tests/test_api_usuarios.py`: `test_listar_como_admin_devuelve_200`, `test_listar_como_usuario_normal_devuelve_403`. Panel en `front/gui/vista.js` (`mostrarUsuarios`). PR #6, #8 y #17. |
| RF-08 | Comprobar si un usuario está activo (administrador) | hecho | `GET /usuarios/{id_usuario}/activo`; `ServicioUsuarios.esta_activo`. Pruebas en `tests/test_api_usuarios.py`: `test_consultar_activo_como_admin`, `test_consultar_activo_como_usuario_normal_devuelve_403`. PR #6. |
| RF-09 | Eliminar usuario | hecho | `DELETE /usuarios/{id_usuario}`; `ServicioUsuarios.eliminar` (la cuenta pasa a estado eliminado; administrador a cualquiera, usuario normal solo la suya). Pruebas en `tests/test_api_usuarios.py`: `test_usuario_normal_no_puede_eliminar_a_otro`, `test_admin_puede_eliminar_a_otro_usuario`, `test_una_cuenta_eliminada_no_puede_volver_a_iniciar_sesion`. PR #7 y PR #17. |
| RF-10 | Creación del primer administrador | hecho | `ServicioUsuarios.crear_admin_inicial` se ejecuta al arrancar (`preparar` en `back/api/dependencias.py`) con `ADMIN_EMAIL` y `ADMIN_PASSWORD`; no modifica cuentas existentes. Pruebas: `tests/test_admin_inicial.py` (14), por ejemplo `test_crea_un_administrador_activo` y `test_un_usuario_registrado_normalmente_nunca_es_administrador`. PR #15. Por verificar: que el administrador exista en la base de producción. |

## No funcionales

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| RNF-01 | Persistencia en una base de datos real | hecho | `back/datos/mongo.py` (MongoDB, índice único para el email, TTL para sesiones y tokens); se usa si hay `MONGODB_URI` (`back/api/dependencias.py`). Pruebas con `mongomock`: `tests/test_repositorios.py` (19), que repite los mismos casos para memoria y MongoDB. PR #14. Por verificar: prueba de persistencia en producción (registrar un usuario, forzar una revisión nueva y volver a entrar). |
| RNF-02 | Secretos fuera del código y `.env.example` | hecho | `.env.example` con 15 nombres y sin valores; `.env` en `.gitignore`; `back/config.py` lee todo del entorno. Revisión del historial completo (hasta `9b45608`, todas las ramas descargadas) con patrones de cadenas de conexión con credenciales, claves de Brevo, tokens de GitHub, secretos e identificadores de cliente de Google y claves privadas: sin coincidencias. |
| RNF-03 | Hash seguro de contraseñas | hecho | `back/logica/seguridad.py` con `argon2-cffi`. Pruebas en `tests/test_usuarios.py`: `test_registrar_guarda_hash_y_no_la_contrasena`, `test_hash_no_acepta_contrasena_incorrecta`, `test_registrar_con_contrasena_corta_falla`. PR #10. |
| RNF-04 | Rutas protegidas por sesión y rol | hecho | Dependencia `usuario_de_sesion` en `back/api/dependencias.py`; el rol se comprueba en la lógica. Pruebas: `test_sesion_sin_login_devuelve_401` (`tests/test_api_auth.py`) y `test_listar_como_usuario_normal_devuelve_403` (`tests/test_api_usuarios.py`). PR #12. |
| RNF-05 | Despliegue en cloud con URL pública | hecho | `Dockerfile` (imagen `python:3.14-slim`, `uvicorn` en el puerto de la variable `PORT`); la URL pública está en el [README](../README.md). PR #3 y PR #4 (rama de prueba de despliegue). Por verificar: que la URL responda hoy; no es accesible desde el entorno donde se generó este bundle. |
| RNF-06 | Pruebas unitarias de la lógica (5 o más) | hecho | 465 pruebas en 24 archivos de `tests/` (`pytest --collect-only`); las de la lógica de usuarios están en `tests/test_usuarios.py` (23) y `tests/test_auth.py` (11), con casos de error como `test_alta_con_email_duplicado_falla`. Un único comando documentado en el [README](../README.md): `pytest`. Incidencia resuelta en el PR #31: entre el 2026-11-17 y el 2026-11-30, 9 pruebas con MongoDB fallaban por usar una fecha fija ya pasada (ver [procesos.md](procesos.md)). |
| RNF-07 | Manejo de errores con feedback al usuario | hecho | `back/api/errores.py` (formato único `{"error": "mensaje"}` y manejador global de errores inesperados); mensajes en el frontend con `mostrarMensaje` (`front/gui/vista.js`) y `ErrorApi` (`front/com/clienteApi.js`). Pruebas: `tests/test_errores_globales.py` (6). PR #8 y PR #20. |
| RNF-08 | Registro de actividad (log) | hecho | `back/logs.py` escribe en la salida estándar con nivel configurable (`LOG_LEVEL`); loggers `splitmate.usuarios`, `splitmate.auth` y `splitmate.api`. Pruebas: `tests/test_logs.py` (9), por ejemplo `test_se_registra_el_alta_de_usuarios` y `test_se_registra_el_inicio_de_sesion_fallido`. PR #16. |

## Proceso

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| PRO-01 | Flujo de trabajo GitHub Flow | hecho | 25 pull requests integrados con commit de merge en `main` (#1 a #22, #31, #32 y #33), una rama por cambio (`feature/…`, `fix/…` y `docs/…`). Excepciones: los dos commits iniciales entraron directamente en `main` (ver [sprint-1.md](sprint-1.md)) y el commit `9b45608` (contrato de proveedor OAuth y Google) no tiene commit de merge; Por verificar en la pestaña Pull requests si se integró con rebase o squash, o directamente. Por verificar: en la pestaña Pull requests de GitHub, que cada PR pasó el CI antes de integrarse. |
| PRO-02 | Integración continua | hecho | `.github/workflows/ci.yml` ejecuta `pytest` con Python 3.14 en cada pull request y en cada push a `main`. PR #2. Por verificar: resultado de las ejecuciones en la pestaña Actions de GitHub (no se pudo leer desde el entorno donde se generó este bundle). |
| PRO-03 | Despliegue continuo | hecho | El [README](../README.md) describe que cada cambio en `main` se despliega en Cloud Run con Cloud Build; el `Dockerfile` está en la raíz. PR #3 y PR #4. Por verificar: el activador de Cloud Build no está en el repositorio, así que hay que comprobarlo en la consola de Google Cloud (activador sobre `main` y último despliegue). |

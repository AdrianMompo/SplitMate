---
type: Decisiones
title: Decisiones de diseño
description: Decisiones técnicas y de proceso detectadas en el repositorio, con su motivo y su estado.
timestamp: 2026-11-30
---

# Decisiones

Cada decisión indica qué se decidió, por qué y su estado. Los motivos que citan el [README](../README.md), un comentario del código o un commit llevan su fuente; el resto los ha escrito la persona autora del proyecto.

## D-01 Backend en FastAPI y frontend en JavaScript sin framework, mismo origen

- **Qué se decidió:** FastAPI para la API y el backend sirve el frontend en módulos ES sin framework (`back/main.py`, `front/`).
- **Por qué:** el README dice que FastAPI es un framework ligero que permite separar API, lógica y datos y servir el frontend desde el mismo origen, y que el frontend sin framework permanece pequeño y separa interfaz, controlador y cliente sin dependencias.
- **Estado:** vigente.

## D-02 Capas con contratos definidos por la lógica

- **Qué se decidió:** la lógica define clases abstractas (repositorios, enviador de correo) y los datos y servicios externos las implementan; `back/api/dependencias.py` elige las implementaciones. Las fronteras se comprueban con `tests/test_arquitectura.py`.
- **Por qué:** según el README, así cambiar de base de datos o de proveedor de correo no toca la lógica.
- **Estado:** vigente. Excepción: `ProveedorGitHub` no tiene contrato en la lógica (ver [arquitectura.md](arquitectura.md)).

## D-03 Repositorio en memoria como primera persistencia

- **Qué se decidió:** empezar con un repositorio en memoria (commit `58e81a2`, PR #5: "lógica de alta de usuario en memoria con pruebas").
- **Por qué:** permite probar el mecanismo en local y comprobar que todo funciona internamente, sin fugas de datos, antes de montar una base de datos desde cero; es mejor ir poco a poco.
- **Estado:** sustituida por D-04 como almacenamiento de la aplicación. El repositorio en memoria sigue en `back/datos/` para las pruebas y para arrancar sin `MONGODB_URI`; el README dice que en ese caso los datos se pierden al reiniciar y se avisa en el log.

## D-04 MongoDB Atlas (M0) como base de datos

- **Qué se decidió:** persistencia en MongoDB Atlas con el plan M0 (`back/datos/mongo.py`, PR #14), y el README recomienda usar una base distinta en local y en producción (`MONGODB_DB`).
- **Por qué:** el README indica que es una base de datos real con capa gratuita permanente, que la misma cadena de conexión sirve en local y en producción y que un índice único garantiza el email único. Además, MongoDB no obliga a definir esquemas, es más flexible que una base relacional y encaja bien con Python.
- **Estado:** vigente.

## D-05 Atlas abierto a conexiones desde cualquier IP

- **Qué se decidió:** permitir conexiones desde cualquier IP a Atlas.
- **Por qué:** el README explica que Cloud Run no tiene IP fija y que se compensa con un usuario de base de datos de contraseña larga y la cadena solo en variables de entorno.
- **Estado:** vigente. Figura en las limitaciones conocidas del README.

## D-06 Sesiones en el servidor con cookie

- **Qué se decidió:** el servidor guarda la sesión y el navegador recibe una cookie `HttpOnly`, `SameSite=Lax` y `Secure` en producción; dura 8 horas y no se renueva (`back/api/dependencias.py`).
- **Por qué:** el código comenta que el cierre de sesión invalida la sesión en el servidor (`back/api/auth.py`). Permite invalidar la sesión de verdad al cerrar sesión o eliminar la cuenta; hay una prueba de que un token robado no vale tras el logout.
- **Estado:** vigente.

## D-07 Contraseñas con argon2

- **Qué se decidió:** hash con `argon2-cffi` (`back/logica/seguridad.py`, PR #10).
- **Por qué:** el README dice que es un hash seguro y que nunca se guardan en claro. La especificación pedía bcrypt o argon2; se eligió argon2 por ser más moderno y resistente a la fuerza bruta.
- **Estado:** vigente.

## D-08 Primer administrador creado al arrancar desde variables de entorno

- **Qué se decidió:** `ADMIN_EMAIL` y `ADMIN_PASSWORD` crean el administrador al arrancar si ese email no existe; la operación es idempotente y nunca promociona una cuenta ya existente (`crear_admin_inicial`, PR #15).
- **Por qué:** el README dice que así es reproducible y no depende de editar la base de datos a mano. Se descartaron promover una cuenta a mano en la base de datos y usar un script manual, porque no son reproducibles.
- **Estado:** vigente. Limitación registrada en el README: la contraseña vive en una variable de entorno.

## D-09 Borrado lógico de usuarios

- **Qué se decidió:** eliminar una cuenta cambia su estado a eliminado; esa cuenta no puede iniciar sesión (`ServicioUsuarios.eliminar`, PR #7).
- **Por qué:** conserva el registro: la cuenta eliminada no puede volver a entrar y los grupos mantienen sus saldos.
- **Estado:** vigente.

## D-10 Confirmación de cuenta provisional con `CONFIRMAR_AUTOMATICAMENTE`

- **Qué se decidió:** hasta que hubiera correo, un interruptor por variable de entorno activaba las cuentas al registrarse. El primer commit que la menciona es `94625bf` (PR #11).
- **Por qué:** el correo necesita un servicio externo, que la especificación sitúa en el Hito 4; mientras tanto el interruptor permitía probar el inicio de sesión.
- **Estado:** sustituida por D-11. La variable sigue existiendo solo como opción de desarrollo; el README advierte de que no se use en producción.

## D-11 Confirmación por correo con token de un solo uso

- **Qué se decidió:** al registrarse, se envía un enlace con un token aleatorio que caduca a las 24 horas y vale una vez; en la base de datos solo se guarda su hash. Se puede reenviar (espera mínima de 60 segundos) y la respuesta no revela si la cuenta existe (`back/logica/confirmacion.py`, `back/api/confirmacion.py`, PR #19).
- **Por qué:** el código comenta que, si se filtrara la base de datos, los enlaces pendientes no se podrían reconstruir. Las 24 horas son un plazo razonable para abrir el correo sin dejar un enlace vigente demasiado tiempo.
- **Estado:** vigente.

## D-12 Brevo por API HTTPS para el correo

- **Qué se decidió:** enviar los correos con la API de Brevo sobre HTTPS (`back/externos/brevo.py`), con un enviador simulado para pruebas y para ejecuciones sin configurar.
- **Por qué:** el README dice que el SMTP directo suele estar bloqueado en nubes gratuitas y que Brevo tiene capa gratuita. Su plan gratuito (300 correos al día) y su API por HTTPS bastaban de sobra para este proyecto.
- **Estado:** vigente. Limitaciones en el README: los correos pueden caer en spam sin dominio propio autenticado y Brevo se usa sin restricción de IP.

## D-13 OAuth con GitHub y una aplicación OAuth por entorno

- **Qué se decidió:** proveedor GitHub con flujo de código de autorización y un `state` aleatorio en cookie de un solo uso (`back/api/oauth.py`, PR #18). Si el correo ya tiene una cuenta pendiente, la activa y anula su contraseña local; si está eliminada, rechaza el acceso; las cuentas nuevas son siempre de rol usuario (`ServicioUsuarios.acceso_externo`).
- **Por qué:** el README explica que se necesitan dos aplicaciones OAuth (local y producción) porque GitHub admite una sola URL de retorno por aplicación, y que en local hay que usar `127.0.0.1` y no `localhost` para que la cookie funcione. El comentario de `acceso_externo` explica que anular la contraseña evita que quien se registró antes con un correo ajeno conserve el acceso. Se eligió GitHub porque cualquier persona con cuenta puede entrar; Google en modo pruebas obligaba a añadir los correos a mano.
- **Estado:** vigente.

## D-14 Ampliar con grupos, gastos y saldos después del Hito 4

- **Qué se decidió:** añadir grupos de gasto compartido, saldos, partes por persona, línea de actividad, recordatorios e invitaciones (PR #21 y PR #22). Los importes se guardan en céntimos enteros.
- **Por qué:** el README dice que los céntimos enteros evitan errores de redondeo. Con el Hito 4 cerrado, se quiso que la aplicación hiciera lo que promete (repartir gastos), como ampliación en ramas aparte.
- **Estado:** vigente. No forma parte de los requisitos del Sprint 1; entró en `main` después de la etiqueta `hito-4`.

## D-15 Formato único de error y registro sin datos sensibles

- **Qué se decidió:** toda respuesta de error usa `{"error": "mensaje"}` y los fallos internos no exponen detalles (`back/api/errores.py`, PR #20); el log escribe en la salida estándar (`back/logs.py`, PR #16).
- **Por qué:** el código comenta que el detalle técnico queda solo en el log del servidor, y el docstring de `back/logs.py` dice que la salida estándar es lo que recoge Cloud Run. El README reconoce que el log guarda el email en los inicios de sesión fallidos.
- **Estado:** vigente.

## D-16 Contenedor en Cloud Run con despliegue por Cloud Build

- **Qué se decidió:** `Dockerfile` en la raíz y Google Cloud Run como destino, con Cloud Build desplegando los cambios de `main` (PR #3).
- **Por qué:** el README dice que es un contenedor con capa gratuita y URL pública, y que el despliegue continuo es automático cada vez que cambia `main`. Además, cumple lo que pide la especificación (nube con capa gratuita y URL pública) y despliega directamente el `Dockerfile`.
- **Estado:** vigente. Por verificar: el activador de Cloud Build no está en el repositorio.

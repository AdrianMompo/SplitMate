---
type: Sprint
title: Sprint 2
description: Objetivo, funcionalidades construidas desde el hito 4, pendientes, comprobaciones por verificar y retrospectiva provisional.
timestamp: 2026-11-30
---

# Sprint 2

**Objetivo (según la persona autora):** dar vida a la aplicación. El Sprint 1 construyó la base para iniciar sesión (usuarios, sesión, roles, capas, base de datos y despliegue). El Sprint 2 va desde el hito 4 hasta una aplicación funcional y completa: repartir gastos entre amigos.

Por verificar: el texto literal de la especificación del Sprint 2, que no estaba disponible al escribir este documento. Cuando se reciba, sus requisitos sustituyen a la tabla de funcionalidades de abajo.

**Estado:** en curso. Referencia: `main` en el commit `9b45608` (2026-11-30). El sprint arranca después de la etiqueta `hito-4` (commit `d619976`, 2026-11-16) y todavía no tiene etiquetas propias: `git tag` solo muestra `hito-1` a `hito-4`.

## Funcionalidades

Los identificadores `FUN-xx` son propios de este documento (no vienen de una especificación). "Hecho" significa que hay código y pruebas; las pruebas usan dobles de MongoDB, de Brevo, de GitHub y de Google, igual que en el Sprint 1 (ver [procesos.md](procesos.md)). Las rutas están en [arquitectura.md](arquitectura.md).

| ID | Funcionalidad | Estado | Evidencia |
|---|---|---|---|
| FUN-01 | Grupos de gasto compartido: crear, listar y ver; solo los miembros acceden | hecho | `ServicioGrupos` en `back/logica/grupos.py`; `back/api/grupos.py`; repositorios en `back/datos/` (MongoDB y memoria). Si el grupo no existe o no eres miembro, el error es el mismo. Pruebas: `tests/test_grupos.py` (56) y `tests/test_api_grupos.py` (6), por ejemplo `test_un_no_miembro_no_puede_ver_el_grupo_ni_saber_que_existe` y `test_todas_las_rutas_exigen_sesion`. Límites en el código: 60 caracteres de nombre, 50 grupos por usuario y 30 miembros por grupo. PR #21. |
| FUN-02 | Añadir miembros por email | hecho | `ServicioGrupos.anadir_miembro`; `POST /grupos/{grupo_id}/miembros`. Pruebas en `tests/test_grupos.py`: `test_anadir_miembro_por_email`, `test_anadir_a_una_cuenta_eliminada_falla`, `test_no_se_puede_anadir_dos_veces`. PR #21. |
| FUN-03 | Gastos, saldos y propuesta de pagos | hecho | `registrar_gasto` y `back/logica/saldos.py` (`repartir`, `calcular_saldos`, `simplificar`). Importes en céntimos enteros; el reparto no pierde ni inventa céntimos. Pruebas: `tests/test_saldos.py` (84), por ejemplo `test_repartir_nunca_pierde_ni_inventa_centimos` y `test_propiedad_los_saldos_suman_cero_y_las_transferencias_los_saldan`; `test_registrar_un_gasto_y_ver_los_saldos` en `tests/test_grupos.py`; `test_el_importe_decimal_no_se_acepta` en `tests/test_api_grupos.py`. Solo quien registró el gasto o creó el grupo puede borrarlo (`test_solo_quien_registro_el_gasto_o_el_creador_lo_borra`). PR #21. |
| FUN-04 | Pagos entre miembros (liquidaciones) | hecho | `registrar_liquidacion`; `POST /grupos/{grupo_id}/liquidaciones`; solo quien paga o quien cobra. Pruebas en `tests/test_grupos.py`: `test_un_pago_salda_la_deuda`, `test_un_tercero_no_puede_registrar_un_pago_ajeno`. PR #21. |
| FUN-05 | Partes por persona en cada gasto | hecho | Parámetro `pesos` de `registrar_gasto` (de 1 a 10, solo para quienes participan) y `repartir` con el método del mayor resto. Pruebas: `test_repartir_con_pesos_en_proporcion` y `test_propiedad_con_pesos_la_suma_siempre_es_exacta` en `tests/test_saldos.py`; `test_un_peso_fuera_de_rango_se_rechaza` en `tests/test_grupos_novedades.py`; `test_gasto_con_pesos_por_api` en `tests/test_api_novedades.py`. PR #22. |
| FUN-06 | Línea de actividad del grupo | hecho | `ServicioGrupos._anotar` y `listar_actividad` (últimas 50 entradas, solo ids, importes y conceptos); se devuelve en `GET /grupos/{grupo_id}`. Pruebas: `test_la_actividad_registra_cada_accion_y_la_mas_reciente_va_primero` y `test_la_actividad_es_privada_del_grupo` en `tests/test_grupos_novedades.py`; `test_la_actividad_se_devuelve_en_el_detalle` en `tests/test_api_novedades.py`. PR #22. |
| FUN-07 | Recordatorios por correo a quien debe dinero | hecho | `ServicioGrupos.recordar`; `POST /grupos/{grupo_id}/recordatorios`. Solo quien cobra, máximo uno al día por persona, y si el envío falla no queda rastro. Pruebas: `test_solo_puede_recordar_quien_es_acreedor`, `test_un_solo_recordatorio_al_dia_por_persona` y `test_si_falla_el_envio_se_avisa_y_no_queda_rastro` en `tests/test_grupos_novedades.py`; `test_recordatorio_por_api` en `tests/test_api_novedades.py`. PR #22. Por verificar: que el correo llegue en la URL pública (misma comprobación que RF-02). |
| FUN-08 | Invitaciones por correo a quien no tiene cuenta | hecho | `anadir_miembro` envía la invitación si el email no tiene una cuenta activa; las invitaciones se aceptan en `listar_grupos` cuando entra alguien con ese email. Caducan a los 14 días y hay un máximo de 10 pendientes por grupo. Pruebas: `test_quien_se_registra_con_el_email_invitado_entra_en_el_grupo`, `test_una_invitacion_no_vale_para_otro_email` y `test_una_invitacion_caducada_no_se_acepta` en `tests/test_grupos_novedades.py`; `test_invitar_a_alguien_sin_cuenta_por_api` en `tests/test_api_novedades.py`. PR #22. |
| FUN-09 | Interfaz rediseñada | hecho | `front/gui/index.html`, `estilos.css` y `vista.js`; fuentes tipográficas en `front/gui/fuentes/` (archivos `woff2` con sus licencias). El HTML y el CSS no cargan recursos de direcciones externas (solo el espacio de nombres de SVG). `estilos.css` respeta `prefers-reduced-motion`. `tests/test_front.py` (3) comprueba que se sirven los archivos, fuentes incluidas; el aspecto y las animaciones no tienen pruebas automáticas. PR #33 (commit `bf9caf4`); la interfaz oscura es de PR #21. |
| FUN-10 | Inicio de sesión con Google y contrato de proveedor OAuth | hecho | `back/logica/oauth.py` (contrato), `back/externos/oauth2.py` (base común), `back/externos/google.py` y `back/api/oauth.py` (un solo flujo para todos los proveedores). Pruebas: `tests/test_google.py` (15) y `tests/test_api_oauth.py` (32), por ejemplo `test_el_mismo_correo_por_los_dos_proveedores_es_la_misma_cuenta` y `test_el_state_de_un_proveedor_no_vale_para_otro`. Commit `9b45608` (ver D-17 en [decisiones.md](decisiones.md)). Por verificar: que Google funcione en la URL pública (cliente OAuth creado y variables `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET` en Cloud Run). |

## Cifras

Obtenidas con comandos sobre `main` en `9b45608`:

- 8 commits sin contar merges desde `hito-4` (`git rev-list --count --no-merges hito-4..origin/main`).
- 5 pull requests integrados con commit de merge desde `hito-4` (#21, #22, #31, #32 y #33). El commit `9b45608` no tiene commit de merge (Por verificar: pestaña Pull requests).
- 465 pruebas en 24 archivos, todas en verde (`pytest`, 2026-11-30).
- 21 rutas definidas en la API y 15 variables de entorno en `.env.example` (ver [arquitectura.md](arquitectura.md)).

## Qué falta

Limitaciones que el [README](../README.md) reconoce en su sección Limitaciones conocidas y que tocan a la funcionalidad:

- Los gastos no se pueden editar (solo borrar y volver a crear).
- El reparto es siempre por partes enteras.
- No hay un límite global de correos por usuario (invitaciones y recordatorios).
- Una cuenta eliminada sigue figurando en los grupos donde estaba, para que los saldos cuadren.
- Para añadir a alguien a un grupo basta su email, así que cualquier usuario con sesión puede comprobar si un correo está registrado.

Candidatos que ya figuraban en el Sprint 1 y siguen sin hacerse: límite de intentos de inicio de sesión, token anti-CSRF (hoy se apoya en `SameSite=Lax`), renovación de la sesión (hoy dura 8 horas fijas) y dominio propio autenticado para el correo. El contrato en la lógica para los proveedores de OAuth, que era otro candidato, está hecho (FUN-10).

Con las diez funcionalidades de la tabla la aplicación cumple el objetivo del sprint. Los candidatos anteriores quedan como trabajo futuro; lo que sí falta para cerrar el sprint son las comprobaciones en producción de la tabla siguiente.

## Comprobaciones pendientes (Por verificar)

| Qué comprobar | Requisito | Dónde mirar |
|---|---|---|
| Que `CONFIRMAR_AUTOMATICAMENTE` no esté activada y que los correos (confirmación, invitación y recordatorio) lleguen en producción | RF-02, FUN-07, FUN-08 | Variables del servicio de Cloud Run y prueba en la URL pública. |
| Que el inicio de sesión con GitHub y con Google funcione en producción | RF-04, FUN-10 | Prueba en la URL pública. En Google Cloud, la pantalla de consentimiento en modo de prueba solo admite usuarios de prueba. |
| Que el administrador inicial exista en la base de producción | RF-10 | Inicio de sesión como administrador en la URL pública. |
| Que los datos (usuarios y grupos) persistan al desplegar una revisión nueva | RNF-01 | Registrar un usuario, forzar un despliegue e iniciar sesión otra vez. |
| Que la URL pública responda | RNF-05 | Abrir la URL del README. |
| Resultado de las ejecuciones del CI, también entre el 2026-11-17 y el 2026-11-30 | PRO-02 | Pestaña Actions de GitHub. |
| Que cada PR pasó el CI antes de integrarse, cómo se integró `9b45608`, estado de los PR #26 y #29 y origen de los commits iniciales | PRO-01 | Pestaña Pull requests de GitHub. |
| Activador de Cloud Build sobre `main` y último despliegue | PRO-03 | Consola de Google Cloud. |
| Fecha límite de cada sprint y texto literal de su especificación | Sprint | Tablero y PDF de cada especificación. |

## Retrospectiva provisional

El sprint sigue en curso; esta sección se cierra cuando termine.

### Hechos

Ver [Cifras](#cifras). Las diez funcionalidades de la tabla están hechas; lo que falta está en [Qué falta](#qué-falta).

### Qué funcionó

- La arquitectura por capas del Sprint 1: añadir grupos, saldos, invitaciones y un segundo proveedor de OAuth no obligó a reescribir lo anterior, y las pruebas de arquitectura siguen en verde.
- Las pruebas como red de seguridad: las de datos aleatorios protegen el reparto del dinero, y las del OAuth destaparon un error 500 que ya existía.
- Poner límites desde el principio (invitaciones, miembros, recordatorios), para que una función útil no se convierta en un problema.

### Qué cambiarías

- La planificación: como en el Sprint 1, el trabajo se concentró al final. Repartirlo y etiquetar hitos también en este sprint (el trabajo posterior a `hito-4` no tiene etiquetas propias) haría el avance más fácil de seguir.
- Hacer las pruebas independientes del reloj desde el principio, para no repetir la incidencia de las nueve pruebas que fallaban por la fecha.
- Comprobar en producción cada funcionalidad nueva (correos, OAuth, persistencia) en lugar de confiar solo en las pruebas con dobles.

"""Inicio de sesión con un proveedor externo (OAuth 2.0, flujo de código de autorización).
El mismo flujo sirve para todos los proveedores: /auth/github/..., /auth/google/..."""
import logging
import secrets

from fastapi import APIRouter, Cookie, Depends
from fastapi.responses import RedirectResponse

from back import config
from back.api import dependencias as dep
from back.logica.auth import ServicioAuth
from back.logica.errores import CuentaNoDisponible, DatosInvalidos
from back.logica.oauth import ErrorProveedor, ProveedorOAuth, SinEmailVerificado

log = logging.getLogger("splitmate.oauth")

router = APIRouter(prefix="/auth/{nombre}", tags=["auth"])

COOKIE_STATE = "oauth_state"


def _ruta(proveedor: ProveedorOAuth) -> str:
    return f"/auth/{proveedor.nombre}"


def _redirect_uri(proveedor: ProveedorOAuth) -> str:
    return f"{config.BASE_URL}{_ruta(proveedor)}/callback"


def _error(codigo: str, proveedor: ProveedorOAuth) -> RedirectResponse:
    """Los fallos vuelven a la portada con un código fijo (nunca texto del proveedor)."""
    respuesta = RedirectResponse(f"/?error={codigo}", status_code=303)
    respuesta.delete_cookie(COOKIE_STATE, path=_ruta(proveedor))  # el state vale una sola vez
    return respuesta


@router.get("/login")
def login(proveedor: ProveedorOAuth = Depends(dep.get_proveedor)):
    if not proveedor.configurado():
        log.warning("OAuth con %s no configurado", proveedor.nombre)
        return RedirectResponse("/?error=oauth_no_configurado", status_code=303)
    # state aleatorio contra CSRF: se guarda en una cookie y el proveedor nos lo devuelve
    state = secrets.token_urlsafe(32)
    respuesta = RedirectResponse(
        proveedor.url_autorizacion(state, _redirect_uri(proveedor)), status_code=303
    )
    respuesta.set_cookie(
        COOKIE_STATE, state,
        httponly=True, samesite="lax", secure=dep.COOKIE_SEGURA,
        max_age=600, path=_ruta(proveedor),  # cada proveedor tiene su propio state
    )
    return respuesta


@router.get("/callback")
def callback(
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    oauth_state: str | None = Cookie(default=None),
    proveedor: ProveedorOAuth = Depends(dep.get_proveedor),
    auth: ServicioAuth = Depends(dep.get_auth),
):
    if error:
        log.info("El usuario canceló el acceso con %s", proveedor.nombre)
        return _error("oauth_cancelado", proveedor)
    if (not code or not state or not oauth_state
            or not secrets.compare_digest(state.encode(), oauth_state.encode())):
        log.warning("Callback de %s con state no válido", proveedor.nombre)
        return _error("oauth_fallo", proveedor)
    try:
        email = proveedor.obtener_email_verificado(code, _redirect_uri(proveedor))
        token, _ = auth.login_externo(email)
    except (SinEmailVerificado, DatosInvalidos):
        return _error("oauth_sin_email", proveedor)
    except ErrorProveedor:
        log.warning("Fallo al hablar con %s", proveedor.nombre)
        return _error("oauth_fallo", proveedor)
    except CuentaNoDisponible:
        return _error("cuenta_eliminada", proveedor)
    respuesta = RedirectResponse("/", status_code=303)
    dep.poner_cookie_sesion(respuesta, token)
    respuesta.delete_cookie(COOKIE_STATE, path=_ruta(proveedor))
    return respuesta

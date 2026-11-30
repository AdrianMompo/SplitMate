from urllib.parse import parse_qs, urlparse

import httpx
import pytest

from back.externos.google import ProveedorGoogle
from back.logica.oauth import ErrorProveedor, SinEmailVerificado

REDIRECT = "http://127.0.0.1:8000/auth/google/callback"


def _proveedor(manejador):
    cliente = httpx.Client(transport=httpx.MockTransport(manejador))
    return ProveedorGoogle("id-publico", "secreto-privado", cliente)


def _google(usuario, token="tok", estado_token=200, estado_usuario=200, peticiones=None):
    def manejador(peticion: httpx.Request):
        if peticiones is not None:
            peticiones.append(peticion)
        if peticion.url.host == "oauth2.googleapis.com":
            cuerpo = {"access_token": token} if token else {"error": "invalid_grant"}
            return httpx.Response(estado_token, json=cuerpo)
        assert peticion.url.host == "openidconnect.googleapis.com"
        assert peticion.headers["Authorization"] == "Bearer tok"
        return httpx.Response(estado_usuario, json=usuario)
    return manejador


def test_la_url_de_autorizacion_pide_openid_email_y_no_lleva_el_secreto():
    url = _proveedor(_google({})).url_autorizacion("estado-1", REDIRECT)
    assert url.startswith("https://accounts.google.com/o/oauth2/v2/auth?")
    consulta = parse_qs(urlparse(url).query)
    assert consulta["client_id"] == ["id-publico"] and consulta["state"] == ["estado-1"]
    assert consulta["scope"] == ["openid email"] and consulta["response_type"] == ["code"]
    assert consulta["redirect_uri"] == [REDIRECT]
    assert "secreto-privado" not in url


def test_sin_credenciales_no_esta_configurado():
    assert not ProveedorGoogle("", "").configurado()
    assert not ProveedorGoogle("id", "").configurado()
    assert _proveedor(_google({})).configurado()


def test_el_nombre_va_en_la_url():
    assert ProveedorGoogle.nombre == "google"


def test_canjea_el_codigo_con_grant_type_y_devuelve_el_correo_verificado():
    peticiones = []
    usuario = {"sub": "1", "email": "ana@gmail.com", "email_verified": True}
    email = _proveedor(_google(usuario, peticiones=peticiones)).obtener_email_verificado("cod", REDIRECT)
    assert email == "ana@gmail.com"
    cuerpo = parse_qs(peticiones[0].content.decode())
    assert cuerpo["grant_type"] == ["authorization_code"] and cuerpo["code"] == ["cod"]
    assert cuerpo["redirect_uri"] == [REDIRECT] and cuerpo["client_secret"] == ["secreto-privado"]


def test_acepta_email_verified_como_texto_true():
    usuario = {"email": "ana@gmail.com", "email_verified": "true"}
    assert _proveedor(_google(usuario)).obtener_email_verificado("c", REDIRECT) == "ana@gmail.com"


@pytest.mark.parametrize("usuario", [
    {"email": "ana@gmail.com", "email_verified": False},
    {"email": "ana@gmail.com", "email_verified": "false"},
    {"email": "ana@gmail.com"},
    {"email_verified": True},
    {},
])
def test_sin_correo_verificado_falla(usuario):
    with pytest.raises(SinEmailVerificado):
        _proveedor(_google(usuario)).obtener_email_verificado("c", REDIRECT)


def test_codigo_rechazado_por_google_falla():
    with pytest.raises(ErrorProveedor):
        _proveedor(_google({}, token=None, estado_token=400)).obtener_email_verificado("malo", REDIRECT)


def test_respuesta_sin_token_falla():
    with pytest.raises(ErrorProveedor):
        _proveedor(_google({}, token=None)).obtener_email_verificado("malo", REDIRECT)


def test_error_http_al_pedir_los_datos_falla():
    with pytest.raises(ErrorProveedor):
        _proveedor(_google({}, estado_usuario=500)).obtener_email_verificado("c", REDIRECT)


def test_respuesta_que_no_es_un_objeto_falla():
    with pytest.raises(ErrorProveedor):
        _proveedor(_google(["no", "es", "un", "objeto"])).obtener_email_verificado("c", REDIRECT)


def test_un_fallo_de_red_se_convierte_en_error_del_proveedor():
    def caido(peticion):
        raise httpx.ConnectError("sin red")
    with pytest.raises(ErrorProveedor):
        _proveedor(caido).obtener_email_verificado("c", REDIRECT)

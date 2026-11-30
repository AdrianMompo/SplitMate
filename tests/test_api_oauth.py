from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient

from back.api import dependencias as dep
from back.api.dependencias import get_auth, get_servicio
from back.datos.memoria import RepositorioMemoria
from back.datos.sesiones_memoria import RepositorioSesionesMemoria
from back.logica.auth import ServicioAuth
from back.logica.modelos import Estado
from back.logica.oauth import ErrorProveedor, ProveedorOAuth, SinEmailVerificado
from back.logica.servicio import ServicioUsuarios
from back.main import app

NOMBRES = ["github", "google"]


class ProveedorFalso(ProveedorOAuth):
    def __init__(self, nombre, resultado="ana@ejemplo.com", configurado=True):
        self.nombre = nombre
        self.resultado = resultado
        self._configurado = configurado

    def configurado(self):
        return self._configurado

    def url_autorizacion(self, state, redirect_uri):
        return f"https://{self.nombre}.ejemplo/autorizar?state={state}&redirect_uri={redirect_uri}"

    def obtener_email_verificado(self, code, redirect_uri):
        if isinstance(self.resultado, Exception):
            raise self.resultado
        return self.resultado


@pytest.fixture
def entorno(monkeypatch):
    usuarios = ServicioUsuarios(RepositorioMemoria())
    auth = ServicioAuth(usuarios, RepositorioSesionesMemoria())
    proveedores = {nombre: ProveedorFalso(nombre) for nombre in NOMBRES}
    for nombre, proveedor in proveedores.items():
        monkeypatch.setitem(dep.PROVEEDORES_OAUTH, nombre, lambda p=proveedor: p)
    app.dependency_overrides[get_servicio] = lambda: usuarios
    app.dependency_overrides[get_auth] = lambda: auth
    cliente = TestClient(app, follow_redirects=False)
    yield cliente, usuarios, proveedores
    app.dependency_overrides.clear()


@pytest.fixture(params=NOMBRES)
def nombre(request):
    """Cada prueba que lo pida se ejecuta una vez por proveedor: el flujo es el mismo."""
    return request.param


def _iniciar_flujo(cliente, nombre):
    r = cliente.get(f"/auth/{nombre}/login")
    state = parse_qs(urlparse(r.headers["location"]).query)["state"][0]
    return r, state


def test_login_redirige_al_proveedor_con_state_y_cookie(entorno, nombre):
    cliente, _, _ = entorno
    r, state = _iniciar_flujo(cliente, nombre)
    assert r.status_code == 303
    assert r.headers["location"].startswith(f"https://{nombre}.ejemplo/")
    assert cliente.cookies.get("oauth_state") == state
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and f"path=/auth/{nombre}" in cookie


def test_el_retorno_apunta_al_callback_del_proveedor(entorno, nombre):
    cliente, _, _ = entorno
    r, _ = _iniciar_flujo(cliente, nombre)
    retorno = parse_qs(urlparse(r.headers["location"]).query)["redirect_uri"][0]
    assert retorno == f"http://127.0.0.1:8000/auth/{nombre}/callback"


def test_cada_inicio_genera_un_state_distinto(entorno, nombre):
    cliente, _, _ = entorno
    assert _iniciar_flujo(cliente, nombre)[1] != _iniciar_flujo(cliente, nombre)[1]


def test_sin_configurar_vuelve_con_error(entorno, nombre):
    cliente, _, proveedores = entorno
    proveedores[nombre]._configurado = False
    r = cliente.get(f"/auth/{nombre}/login")
    assert r.headers["location"] == "/?error=oauth_no_configurado"


def test_callback_correcto_crea_la_sesion_y_entra(entorno, nombre):
    cliente, usuarios, _ = entorno
    _, state = _iniciar_flujo(cliente, nombre)
    r = cliente.get(f"/auth/{nombre}/callback", params={"code": "c", "state": state})
    assert r.status_code == 303 and r.headers["location"] == "/"
    sesion = cliente.get("/auth/sesion")
    assert sesion.status_code == 200 and sesion.json()["email"] == "ana@ejemplo.com"
    assert usuarios.repositorio.obtener_por_email("ana@ejemplo.com").estado == Estado.ACTIVO


def test_callback_con_state_distinto_se_rechaza(entorno, nombre):
    cliente, _, _ = entorno
    _iniciar_flujo(cliente, nombre)
    r = cliente.get(f"/auth/{nombre}/callback", params={"code": "c", "state": "otro"})
    assert r.headers["location"] == "/?error=oauth_fallo"
    assert cliente.get("/auth/sesion").status_code == 401


def test_callback_con_state_no_ascii_se_rechaza_sin_error_del_servidor(entorno, nombre):
    cliente, _, _ = entorno
    _iniciar_flujo(cliente, nombre)
    r = cliente.get(f"/auth/{nombre}/callback", params={"code": "c", "state": "ñandú"})
    assert r.headers["location"] == "/?error=oauth_fallo"


def test_callback_sin_flujo_previo_se_rechaza(entorno, nombre):
    cliente, _, _ = entorno
    r = cliente.get(f"/auth/{nombre}/callback", params={"code": "c", "state": "x"})
    assert r.headers["location"] == "/?error=oauth_fallo"


def test_callback_sin_codigo_se_rechaza(entorno, nombre):
    cliente, _, _ = entorno
    _, state = _iniciar_flujo(cliente, nombre)
    r = cliente.get(f"/auth/{nombre}/callback", params={"state": state})
    assert r.headers["location"] == "/?error=oauth_fallo"


def test_callback_cancelado_por_el_usuario(entorno, nombre):
    cliente, _, _ = entorno
    r = cliente.get(f"/auth/{nombre}/callback", params={"error": "access_denied"})
    assert r.headers["location"] == "/?error=oauth_cancelado"


@pytest.mark.parametrize("fallo,codigo", [
    (SinEmailVerificado("x"), "oauth_sin_email"),
    (ErrorProveedor("x"), "oauth_fallo"),
])
def test_fallos_del_proveedor_vuelven_con_codigo_fijo(entorno, nombre, fallo, codigo):
    cliente, _, proveedores = entorno
    proveedores[nombre].resultado = fallo
    _, state = _iniciar_flujo(cliente, nombre)
    r = cliente.get(f"/auth/{nombre}/callback", params={"code": "c", "state": state})
    assert r.headers["location"] == f"/?error={codigo}"
    assert cliente.get("/auth/sesion").status_code == 401


def test_cuenta_eliminada_no_entra_por_oauth(entorno, nombre):
    cliente, usuarios, _ = entorno
    u = usuarios.acceso_externo("ana@ejemplo.com")
    u.estado = Estado.ELIMINADO
    usuarios.repositorio.actualizar(u)
    _, state = _iniciar_flujo(cliente, nombre)
    r = cliente.get(f"/auth/{nombre}/callback", params={"code": "c", "state": state})
    assert r.headers["location"] == "/?error=cuenta_eliminada"
    assert cliente.get("/auth/sesion").status_code == 401


def test_el_state_solo_vale_una_vez(entorno, nombre):
    cliente, _, _ = entorno
    _, state = _iniciar_flujo(cliente, nombre)
    cliente.get(f"/auth/{nombre}/callback", params={"code": "c", "state": state})
    cliente.cookies.delete("sesion")
    r = cliente.get(f"/auth/{nombre}/callback", params={"code": "c", "state": state})
    assert r.headers["location"] == "/?error=oauth_fallo"


# ---------- varios proveedores a la vez ----------
def test_un_proveedor_desconocido_da_404(entorno):
    cliente, _, _ = entorno
    assert cliente.get("/auth/facebook/login").status_code == 404
    assert cliente.get("/auth/facebook/callback", params={"code": "c", "state": "x"}).status_code == 404


def test_el_state_de_un_proveedor_no_vale_para_otro(entorno):
    cliente, _, _ = entorno
    _, state = _iniciar_flujo(cliente, "github")
    r = cliente.get("/auth/google/callback", params={"code": "c", "state": state})
    assert r.headers["location"] == "/?error=oauth_fallo"
    assert cliente.get("/auth/sesion").status_code == 401


def test_el_mismo_correo_por_los_dos_proveedores_es_la_misma_cuenta(entorno):
    cliente, usuarios, _ = entorno
    _, state = _iniciar_flujo(cliente, "github")
    cliente.get("/auth/github/callback", params={"code": "c", "state": state})
    id_github = cliente.get("/auth/sesion").json()["id"]
    cliente.cookies.delete("sesion")
    _, state = _iniciar_flujo(cliente, "google")
    cliente.get("/auth/google/callback", params={"code": "c", "state": state})
    assert cliente.get("/auth/sesion").json()["id"] == id_github
    assert len(usuarios.repositorio.listar()) == 1


def test_el_registro_real_sabe_construir_los_dos_proveedores():
    assert dep.get_proveedor("github").nombre == "github"
    assert dep.get_proveedor("google").nombre == "google"

"""Parte común de los proveedores OAuth 2.0 de código de autorización. Cada proveedor
(GitHub, Google...) solo declara sus direcciones y cómo obtiene el correo verificado."""
from abc import abstractmethod
from typing import Optional
from urllib.parse import urlencode

import httpx

from back.logica.oauth import ErrorProveedor, ProveedorOAuth


class ProveedorOAuth2(ProveedorOAuth):
    etiqueta: str                   # nombre para los mensajes ("GitHub")
    URL_AUTORIZACION: str
    URL_TOKEN: str
    SCOPE: str
    PARAMS_AUTORIZACION: dict = {}  # parámetros propios del proveedor en la URL de acceso
    PARAMS_TOKEN: dict = {}         # ... y al canjear el código

    def __init__(self, client_id: str, client_secret: str,
                 cliente: Optional[httpx.Client] = None):
        self._client_id = client_id
        self._client_secret = client_secret
        # Se puede inyectar un cliente (en las pruebas, con httpx.MockTransport)
        self._cliente = cliente or httpx.Client(timeout=10)

    def configurado(self) -> bool:
        return bool(self._client_id and self._client_secret)

    def url_autorizacion(self, state: str, redirect_uri: str) -> str:
        parametros = urlencode({
            "client_id": self._client_id,
            "redirect_uri": redirect_uri,
            "scope": self.SCOPE,
            "state": state,
            **self.PARAMS_AUTORIZACION,
        })
        return f"{self.URL_AUTORIZACION}?{parametros}"

    def obtener_email_verificado(self, code: str, redirect_uri: str) -> str:
        try:
            return self._email_verificado(self._canjear_codigo(code, redirect_uri))
        except httpx.HTTPError as error:
            raise ErrorProveedor(f"No se pudo hablar con {self.etiqueta}") from error

    def _canjear_codigo(self, code: str, redirect_uri: str) -> str:
        r = self._cliente.post(
            self.URL_TOKEN,
            headers={"Accept": "application/json"},
            data={
                "client_id": self._client_id,
                "client_secret": self._client_secret,
                "code": code,
                "redirect_uri": redirect_uri,
                **self.PARAMS_TOKEN,
            },
        )
        cuerpo = self._json(r, "la petición del token")
        token = cuerpo.get("access_token") if isinstance(cuerpo, dict) else None
        if not token:
            raise ErrorProveedor(f"{self.etiqueta} no ha dado un token (código no válido)")
        return token

    def _json(self, respuesta: httpx.Response, que: str):
        """Cuerpo JSON de una respuesta correcta; si no lo es, ErrorProveedor."""
        if respuesta.status_code != 200:
            raise ErrorProveedor(f"{self.etiqueta} rechazó {que}")
        try:
            return respuesta.json()
        except ValueError:
            raise ErrorProveedor(f"Respuesta de {self.etiqueta} no válida")

    @abstractmethod
    def _email_verificado(self, token: str) -> str:
        """Pide al proveedor el correo verificado con el token de acceso."""

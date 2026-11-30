"""Proveedor Google (OpenID Connect sobre OAuth 2.0). Pide los permisos `openid email`
y lee el correo en el endpoint userinfo; no hace falta validar el id_token porque el
correo se pide directamente a Google por HTTPS con el token de acceso."""
from back.externos.oauth2 import ProveedorOAuth2
from back.logica.oauth import ErrorProveedor, SinEmailVerificado

URL_USERINFO = "https://openidconnect.googleapis.com/v1/userinfo"


class ProveedorGoogle(ProveedorOAuth2):
    nombre = "google"
    etiqueta = "Google"
    URL_AUTORIZACION = "https://accounts.google.com/o/oauth2/v2/auth"
    URL_TOKEN = "https://oauth2.googleapis.com/token"
    SCOPE = "openid email"
    PARAMS_AUTORIZACION = {"response_type": "code"}
    PARAMS_TOKEN = {"grant_type": "authorization_code"}

    def _email_verificado(self, token: str) -> str:
        r = self._cliente.get(URL_USERINFO, headers={"Authorization": f"Bearer {token}"})
        datos = self._json(r, "los datos de la cuenta")
        if not isinstance(datos, dict):
            raise ErrorProveedor("Respuesta de Google no válida")
        email = datos.get("email")
        # Google manda email_verified como booleano (en algunos casos, como "true")
        verificado = datos.get("email_verified") in (True, "true")
        if not email or not verificado:
            raise SinEmailVerificado("La cuenta de Google no tiene correo verificado")
        return email

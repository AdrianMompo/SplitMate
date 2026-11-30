"""Proveedor GitHub (OAuth). Vive fuera de la lógica de negocio: la lógica solo recibe
un email ya verificado, nunca habla con GitHub."""
from back.externos.oauth2 import ProveedorOAuth2
from back.logica.oauth import ErrorProveedor, SinEmailVerificado

URL_EMAILS = "https://api.github.com/user/emails"


class ProveedorGitHub(ProveedorOAuth2):
    nombre = "github"
    etiqueta = "GitHub"
    URL_AUTORIZACION = "https://github.com/login/oauth/authorize"
    URL_TOKEN = "https://github.com/login/oauth/access_token"
    SCOPE = "user:email"

    def _email_verificado(self, token: str) -> str:
        r = self._cliente.get(
            URL_EMAILS,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "SplitMate",
            },
        )
        correos = self._json(r, "la lista de correos")
        if not isinstance(correos, list):
            raise ErrorProveedor("Respuesta de GitHub no válida")
        verificados = [c for c in correos
                       if isinstance(c, dict) and c.get("verified") and c.get("email")]
        if not verificados:
            raise SinEmailVerificado("La cuenta de GitHub no tiene correo verificado")
        principal = next((c for c in verificados if c.get("primary")), verificados[0])
        return principal["email"]

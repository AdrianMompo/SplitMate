from abc import ABC, abstractmethod


class ErrorProveedor(Exception):
    """El proveedor ha fallado o ha rechazado el código."""


class SinEmailVerificado(Exception):
    """La cuenta del proveedor no tiene ningún correo verificado."""


class ProveedorOAuth(ABC):
    """Contrato de un proveedor de inicio de sesión externo (GitHub, Google...).

    Es el patrón Strategy: el flujo de la API es siempre el mismo y cada proveedor solo
    aporta lo que cambia (direcciones, permisos y cómo se lee el correo). La lógica solo
    recibe un email ya verificado; los proveedores concretos viven en back/externos."""

    nombre: str  # aparece en la URL: /auth/<nombre>/login

    @abstractmethod
    def configurado(self) -> bool:
        """Dice si hay credenciales para usarlo."""

    @abstractmethod
    def url_autorizacion(self, state: str, redirect_uri: str) -> str:
        """URL a la que se redirige a la persona. El secreto nunca viaja aquí."""

    @abstractmethod
    def obtener_email_verificado(self, code: str, redirect_uri: str) -> str:
        """Canjea el código y devuelve el email verificado.
        Lanza ErrorProveedor si falla o SinEmailVerificado si no hay ninguno."""

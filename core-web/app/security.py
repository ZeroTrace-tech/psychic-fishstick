import re
from html import escape as _html_escape

_DOMAIN_RE = re.compile(
    r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$"
)
MAX_DOMAIN_LEN = 253
FORBIDDEN_SUBSTRINGS = ("://", "/", "?", "#", "@", " ", "\t", "\n", "\\")


def validate_domain(domain: str) -> str:
    """Valida y devuelve un dominio público limpio. Lanza ValueError si es inválido."""
    if not domain or not isinstance(domain, str):
        raise ValueError("Dominio requerido.")
    domain = domain.strip().lower()
    if len(domain) > MAX_DOMAIN_LEN:
        raise ValueError("El dominio excede los 253 caracteres permitidos.")
    for bad in FORBIDDEN_SUBSTRINGS:
        if bad in domain:
            raise ValueError("El dominio no debe incluir esquema, ruta, puerto, credenciales ni espacios.")
    if not _DOMAIN_RE.match(domain):
        raise ValueError("Formato de dominio inválido. Ejemplo válido: ejemplo.com")
    if domain in {"localhost", "local", "invalid"}:
        raise ValueError("Dominios locales o reservados no están permitidos.")
    return domain


def html_escape(text: str) -> str:
    """Escapa HTML para prevenir XSS reflejado/almacenado al renderizar datos externos."""
    if text is None:
        return ""
    return _html_escape(str(text), quote=True)
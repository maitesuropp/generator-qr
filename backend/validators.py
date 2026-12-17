import ipaddress
import re
from urllib.parse import urlparse

MAX_TEXT_LENGTH = 2000
MAX_URL_LENGTH = 2048

ESQUEMAS_PERMITIDOS = {"http", "https"}
ESQUEMAS_BLOQUEADOS = {"javascript", "data", "vbscript", "file", "ftp", "mailto"}


def validar_texto(data: object) -> str | None:
    """Devuelve un mensaje de error, o None si el texto es válido."""
    if data is None:
        return "Ingresá un texto o enlace."

    if not isinstance(data, str):
        return "El valor debe ser texto."

    text = data.strip()
    if not text:
        return "Ingresá un texto o enlace."

    if len(text) > MAX_TEXT_LENGTH:
        return f"El texto es demasiado largo (máximo {MAX_TEXT_LENGTH} caracteres)."

    if "\x00" in text:
        return "El texto contiene caracteres no válidos."

    # Control chars (permitimos saltos de línea y tab por si se usa texto libre)
    if any(ord(c) < 32 and c not in "\n\r\t" for c in text):
        return "El texto contiene caracteres no válidos."

    esquema = _obtener_esquema(text)
    if esquema:
        if esquema in ESQUEMAS_BLOQUEADOS:
            return f"No se permiten enlaces de tipo '{esquema}:'."
        if esquema not in ESQUEMAS_PERMITIDOS:
            return "Solo se permiten enlaces http o https."
        return _validar_url(text)

    # Caso común: pegar URL sin esquema
    if re.match(r"^www\.", text, re.IGNORECASE):
        return "Agregá http:// o https:// al inicio del enlace."

    return None


def _obtener_esquema(text: str) -> str | None:
    match = re.match(r"^([a-zA-Z][a-zA-Z0-9+.-]*):", text)
    if not match:
        return None
    return match.group(1).lower()


def _validar_url(text: str) -> str | None:
    if len(text) > MAX_URL_LENGTH:
        return f"La URL es demasiado larga (máximo {MAX_URL_LENGTH} caracteres)."

    if any(ch.isspace() for ch in text):
        return "La URL no es válida: tiene espacios o texto extra. Pegá solo el enlace."

    if text.count("://") != 1:
        return "La URL no tiene un formato válido."

    try:
        parsed = urlparse(text)
    except ValueError:
        return "La URL no tiene un formato válido."

    if (parsed.scheme or "").lower() not in ESQUEMAS_PERMITIDOS:
        return "Solo se permiten enlaces http o https."

    host = parsed.hostname
    if not host:
        return "La URL no es válida: falta el dominio."

    if parsed.username or parsed.password:
        return "La URL no debe incluir usuario ni contraseña."

    try:
        port = parsed.port
    except ValueError:
        return "La URL no es válida: el puerto es incorrecto."
    if port is not None and not (1 <= port <= 65535):
        return "La URL no es válida: el puerto es incorrecto."

    if host.lower() == "localhost":
        return None

    if _es_ip(host):
        return None

    if not _dominio_valido(host):
        return "La URL no es válida: el dominio parece incorrecto."

    return None


def _es_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _dominio_valido(host: str) -> bool:
    if not host or len(host) > 253:
        return False
    if host.endswith("."):
        host = host[:-1]
    if not re.fullmatch(r"[a-zA-Z0-9.-]+", host):
        return False

    labels = host.split(".")
    if len(labels) < 2:
        return False

    for label in labels:
        if not label or len(label) > 63:
            return False
        if label.startswith("-") or label.endswith("-"):
            return False

    tld = labels[-1]
    # Acepta TLDs normales (com, ar) y punycode (xn--...)
    if tld.lower().startswith("xn--"):
        return len(tld) >= 6
    return len(tld) >= 2 and tld.isalpha()
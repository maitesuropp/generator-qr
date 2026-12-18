import ipaddress
import re
from urllib.parse import urlparse

MAX_TEXT_LENGTH = 2000
MAX_URL_LENGTH = 2048
MAX_WIFI_SSID_LENGTH = 32
MAX_WIFI_PASSWORD_LENGTH = 63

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
    if "\\x00" in text:
        return "El texto contiene caracteres no válidos."
    if any(ord(c) < 32 and c not in "\\n\\r\\t" for c in text):
        return "El texto contiene caracteres no válidos."
    esquema = _obtener_esquema(text)
    if esquema:
        if esquema in ESQUEMAS_BLOQUEADOS:
            return f"No se permiten enlaces de tipo '{esquema}:'."
        if esquema not in ESQUEMAS_PERMITIDOS:
            return "Solo se permiten enlaces http o https."
        return _validar_url(text)
    if re.match(r"^www\\.", text, re.IGNORECASE):
        return "Agregá http:// o https:// al inicio del enlace."
    return None


def validar_datos_qr(tipo: object, payload: dict) -> str | None:
    if tipo not in {"text", "link", "wifi", "whatsapp"}:
        return "El tipo de QR no es válido."
    if tipo in {"text", "link"}:
        error = validar_texto(payload.get("text"))
        if error:
            return error
        if tipo == "link" and not re.match(r"^https?://", payload["text"].strip(), re.IGNORECASE):
            return "Ingresá un enlace que comience con http:// o https://."
        return None
    if tipo == "wifi":
        ssid = payload.get("ssid")
        password = payload.get("password", "")
        security = payload.get("security", "WPA")
        if not isinstance(ssid, str) or not ssid.strip():
            return "Ingresá el nombre de la red WiFi."
        if len(ssid.strip()) > MAX_WIFI_SSID_LENGTH:
            return "El nombre de la red WiFi no puede superar 32 caracteres."
        if security not in {"WPA", "WEP", "nopass"}:
            return "El tipo de seguridad WiFi no es válido."
        if not isinstance(password, str):
            return "La contraseña WiFi debe ser texto."
        if security == "WPA" and not (8 <= len(password) <= MAX_WIFI_PASSWORD_LENGTH):
            return "La contraseña WPA debe tener entre 8 y 63 caracteres."
        if security == "WEP" and not (5 <= len(password) <= 26):
            return "La contraseña WEP debe tener entre 5 y 26 caracteres."
        if security == "nopass" and password:
            return "Una red abierta no debe tener contraseña."
        return None
    phone = payload.get("phone")
    if not isinstance(phone, str) or not re.fullmatch(r"[+\\d()\\s.-]+", phone):
        return "Ingresá un número de WhatsApp válido con código de país."
    digits = re.sub(r"\\D", "", phone)
    if not 8 <= len(digits) <= 15:
        return "El número de WhatsApp debe tener entre 8 y 15 dígitos."
    message = payload.get("message", "")
    if not isinstance(message, str) or len(message) > 1000:
        return "El mensaje de WhatsApp debe ser texto de hasta 1000 caracteres."
    return None


def _obtener_esquema(text: str) -> str | None:
    match = re.match(r"^([a-zA-Z][a-zA-Z0-9+.-]*):", text)
    return match.group(1).lower() if match else None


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
    if host.lower() == "localhost" or _es_ip(host):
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
        if not label or len(label) > 63 or label.startswith("-") or label.endswith("-"):
            return False
    tld = labels[-1]
    if tld.lower().startswith("xn--"):
        return len(tld) >= 6
    return len(tld) >= 2 and tld.isalpha()

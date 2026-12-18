import hashlib
import re
from urllib.parse import quote, urlparse

import qrcode
from qrcode.image.svg import SvgImage


def _escapar_wifi(valor: str) -> str:
    return re.sub(r"([\\;,:])", r"\\\1", valor)


def construir_contenido_qr(tipo: str, payload: dict) -> str:
    """Construye el contenido escaneable para cada modalidad de QR."""
    if tipo in ("text", "link"):
        return payload.get("text", "").strip()

    if tipo == "wifi":
        ssid = payload.get("ssid", "").strip()
        password = payload.get("password", "")
        seguridad = payload.get("security", "WPA")
        clave = "" if seguridad == "nopass" else _escapar_wifi(password)
        return f"WIFI:T:{seguridad};S:{_escapar_wifi(ssid)};P:{clave};;"

    if tipo == "whatsapp":
        numero = re.sub(r"\\D", "", payload.get("phone", ""))
        mensaje = payload.get("message", "").strip()
        url = f"https://wa.me/{numero}"
        if mensaje:
            url += f"?text={quote(mensaje)}"
        return url

    raise ValueError("Tipo de QR no permitido.")


def nombre_desde_texto(texto: str, formato: str = "png") -> str:
    t = texto.strip()
    parsed = urlparse(t)

    if parsed.scheme in ("http", "https") and parsed.netloc:
        base = parsed.netloc + parsed.path
        if parsed.query:
            base += "_" + parsed.query
    else:
        base = t

    base = re.sub(r'[<>:"/\\\\|?*\\x00-\\x1f]+', "_", base)
    base = re.sub(r"\\s+", "_", base).strip(" ._-")
    base = base[:60] or "qr"

    sufijo = hashlib.md5(t.encode("utf-8")).hexdigest()[:6]
    return f"{base}_{sufijo}.{formato}"


def generar_qr(data: str, color: str = "#000000", fondo: str = "#ffffff", formato: str = "png"):
    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)

    if formato == "svg":
        return qr.make_image(image_factory=SvgImage, fill_color=color, back_color=fondo)

    imagen = qr.make_image(fill_color=color, back_color=fondo).get_image()
    if formato == "jpg":
        return imagen.convert("RGB")
    return imagen

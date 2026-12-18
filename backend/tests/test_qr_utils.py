from qr_utils import construir_contenido_qr, generar_qr, nombre_desde_texto


def test_generar_qr_png():
    imagen = generar_qr("Hola", formato="png")
    assert imagen.mode in ("1", "L", "RGB")
    assert imagen.size[0] > 0 and imagen.size[1] > 0


def test_generar_qr_jpg_en_rgb():
    imagen = generar_qr("Hola", formato="jpg")
    assert imagen.mode == "RGB"


def test_generar_qr_svg():
    imagen = generar_qr("Hola", formato="svg")
    assert hasattr(imagen, "save")


def test_nombre_incluye_formato_y_hash():
    nombre = nombre_desde_texto("https://example.com", "jpg")
    assert nombre.endswith(".jpg")
    assert "example.com" in nombre


def test_contenido_wifi_con_contrasena():
    assert construir_contenido_qr("wifi", {"ssid": "MiRed", "password": "clave1234", "security": "WPA"}) == "WIFI:T:WPA;S:MiRed;P:clave1234;;"


def test_contenido_wifi_escapa_caracteres_especiales():
    contenido = construir_contenido_qr("wifi", {"ssid": "Red;Casa", "password": "clave1234", "security": "WPA"})
    assert "S:Red\\\\;Casa;" in contenido


def test_contenido_wifi_red_abierta():
    assert construir_contenido_qr("wifi", {"ssid": "Libre", "password": "", "security": "nopass"}) == "WIFI:T:nopass;S:Libre;P:;;"


def test_contenido_whatsapp_sin_mensaje():
    assert construir_contenido_qr("whatsapp", {"phone": "+54 9 11 1234-5678", "message": ""}) == "https://wa.me/5491112345678"


def test_contenido_whatsapp_codifica_mensaje():
    assert construir_contenido_qr("whatsapp", {"phone": "5491112345678", "message": "Hola, ¿todo bien?"}) == "https://wa.me/5491112345678?text=Hola%2C%20%C2%BFtodo%20bien%3F"

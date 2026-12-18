from validators import validar_datos_qr, validar_texto


def test_rechaza_texto_vacio():
    assert validar_texto("") is not None
    assert validar_texto("   ") is not None
    assert validar_texto(None) is not None


def test_rechaza_valores_que_no_son_texto():
    assert validar_texto(123) is not None


def test_acepta_texto_comun():
    assert validar_texto("Hola mundo") is None


def test_acepta_url_http_y_https():
    assert validar_texto("https://example.com") is None
    assert validar_texto("http://www.example.com/path") is None


def test_rechaza_url_sin_esquema():
    assert validar_texto("www.example.com") is not None


def test_rechaza_esquemas_peligrosos():
    assert validar_texto("javascript:alert(1)") is not None
    assert validar_texto("file:///etc/passwd") is not None


def test_rechaza_url_sin_dominio():
    assert validar_texto("https:///ruta") is not None


def test_rechaza_texto_demasiado_largo():
    assert validar_texto("a" * 2001) is not None


def test_valida_modos_texto_y_enlace():
    assert validar_datos_qr("text", {"text": "Hola"}) is None
    assert validar_datos_qr("link", {"text": "https://example.com"}) is None
    assert validar_datos_qr("link", {"text": "Hola"}) is not None


def test_valida_wifi_wpa():
    assert validar_datos_qr("wifi", {"ssid": "Casa", "password": "clave1234", "security": "WPA"}) is None


def test_rechaza_wifi_sin_nombre():
    assert validar_datos_qr("wifi", {"ssid": "", "password": "clave1234", "security": "WPA"}) is not None


def test_rechaza_wifi_password_corta():
    assert validar_datos_qr("wifi", {"ssid": "Casa", "password": "123", "security": "WPA"}) is not None


def test_valida_wifi_abierta():
    assert validar_datos_qr("wifi", {"ssid": "Libre", "password": "", "security": "nopass"}) is None


def test_valida_whatsapp_numero_internacional():
    assert validar_datos_qr("whatsapp", {"phone": "+54 9 11 1234-5678", "message": "Hola"}) is None


def test_rechaza_whatsapp_numero_corto():
    assert validar_datos_qr("whatsapp", {"phone": "123", "message": ""}) is not None


def test_rechaza_tipo_desconocido():
    assert validar_datos_qr("otro", {"text": "Hola"}) is not None

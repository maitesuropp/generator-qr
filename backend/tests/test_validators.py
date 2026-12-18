from validators import validar_texto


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

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app as qr_app


def test_api_rechaza_json_invalido():
    cliente = qr_app.app.test_client()
    respuesta = cliente.post("/api/qr", data="no es json", content_type="application/json")
    assert respuesta.status_code == 400
    assert "error" in respuesta.get_json()


def test_api_rechaza_texto_vacio():
    cliente = qr_app.app.test_client()
    respuesta = cliente.post("/api/qr", json={"text": " "})
    assert respuesta.status_code == 400


def test_api_rechaza_formato_no_permitido():
    cliente = qr_app.app.test_client()
    respuesta = cliente.post("/api/qr", json={"text": "Hola", "format": "gif"})
    assert respuesta.status_code == 400


def test_api_devuelve_qr_png(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cliente = qr_app.app.test_client()
    respuesta = cliente.post("/api/qr", json={"text": "Hola", "format": "png"})
    assert respuesta.status_code == 200
    assert respuesta.mimetype == "image/png"
    assert len(respuesta.data) > 0
    assert not (tmp_path / "qrs").exists()


def test_api_rechaza_formato_de_tipo_invalido():
    cliente = qr_app.app.test_client()
    respuesta = cliente.post("/api/qr", json={"text": "Hola", "format": ["png"]})
    assert respuesta.status_code == 400


def test_endpoint_health_devuelve_ok():
    cliente = qr_app.app.test_client()
    respuesta = cliente.get("/api/health")
    assert respuesta.status_code == 200
    assert respuesta.get_json() == {"status": "ok"}


def test_headers_de_seguridad_presentes():
    respuesta = qr_app.app.test_client().get("/api/health")
    assert respuesta.headers["X-Content-Type-Options"] == "nosniff"
    assert respuesta.headers["X-Frame-Options"] == "DENY"
    assert respuesta.headers["Referrer-Policy"] == "no-referrer"
    assert respuesta.headers["Cache-Control"] == "no-store"


def test_api_limita_solicitudes_por_ip(monkeypatch):
    monkeypatch.setenv("QR_RATE_LIMIT", "2 per minute")
    app_limitada = qr_app.crear_app()
    cliente = app_limitada.test_client()
    assert cliente.post("/api/qr", json={"text": ""}).status_code == 400
    assert cliente.post("/api/qr", json={"text": ""}).status_code == 400
    respuesta = cliente.post("/api/qr", json={"text": ""})
    assert respuesta.status_code == 429
    assert "error" in respuesta.get_json()


def test_api_genera_qr_wifi():
    respuesta = qr_app.app.test_client().post("/api/qr", json={"type": "wifi", "ssid": "Casa", "password": "clave1234", "security": "WPA"})
    assert respuesta.status_code == 200
    assert respuesta.mimetype == "image/png"


def test_api_genera_qr_whatsapp():
    respuesta = qr_app.app.test_client().post("/api/qr", json={"type": "whatsapp", "phone": "+54 9 11 1234-5678", "message": "Hola"})
    assert respuesta.status_code == 200
    assert respuesta.mimetype == "image/png"


def test_api_rechaza_wifi_invalido():
    respuesta = qr_app.app.test_client().post("/api/qr", json={"type": "wifi", "ssid": "", "password": "clave1234", "security": "WPA"})
    assert respuesta.status_code == 400


def test_api_rechaza_whatsapp_invalido():
    respuesta = qr_app.app.test_client().post("/api/qr", json={"type": "whatsapp", "phone": "123", "message": ""})
    assert respuesta.status_code == 400

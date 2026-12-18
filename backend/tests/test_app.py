import os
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
    os.makedirs("qrs", exist_ok=True)
    cliente = qr_app.app.test_client()

    respuesta = cliente.post("/api/qr", json={"text": "Hola", "format": "png"})

    assert respuesta.status_code == 200
    assert respuesta.mimetype == "image/png"
    assert len(respuesta.data) > 0

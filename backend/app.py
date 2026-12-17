import io
import os
import re

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

from qr_utils import generar_qr, nombre_desde_texto
from validators import validar_texto

app = Flask(__name__)
CORS(app)

os.makedirs("qrs", exist_ok=True)


@app.post("/api/qr")
def crear_qr():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Solicitud inválida."}), 400

    raw = payload.get("text")
    error = validar_texto(raw)
    if error:
        return jsonify({"error": error}), 400

    data = raw.strip()
    color = payload.get("color", "#000000")
    if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        return jsonify({"error": "El color seleccionado no es válido."}), 400

    try:
        img = generar_qr(data, color)
    except Exception:
        return jsonify({"error": "No se pudo generar el QR. Probá con un texto más corto o distinto."}), 400

    nombre = nombre_desde_texto(data)
    img.save(os.path.join("qrs", nombre))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png", download_name=nombre)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
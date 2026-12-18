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
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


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
    fondo = payload.get("background", "#ffffff")
    formato = payload.get("format", "png")

    if not isinstance(color, str) or not COLOR_RE.fullmatch(color):
        return jsonify({"error": "El color del QR no es válido."}), 400
    if not isinstance(fondo, str) or not COLOR_RE.fullmatch(fondo):
        return jsonify({"error": "El color de fondo no es válido."}), 400
    if formato not in {"png", "jpg", "svg"}:
        return jsonify({"error": "El formato solicitado no es válido."}), 400

    try:
        img = generar_qr(data, color, fondo, formato)
        nombre = nombre_desde_texto(data, formato)
        buf = io.BytesIO()

        if formato == "svg":
            img.save(buf)
            mimetype = "image/svg+xml"
        else:
            pillow_format = "JPEG" if formato == "jpg" else "PNG"
            img.save(os.path.join("qrs", nombre), format=pillow_format)
            img.save(buf, format=pillow_format)
            mimetype = "image/jpeg" if formato == "jpg" else "image/png"

        buf.seek(0)
        return send_file(buf, mimetype=mimetype, download_name=nombre)
    except Exception as exc:
        app.logger.exception("Error al generar QR: %s", exc)
        return jsonify({"error": "No se pudo generar el QR. Revisá los datos y el formato."}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)

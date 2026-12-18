import io
import os
import re

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from qr_utils import generar_qr, nombre_desde_texto
from validators import validar_texto

MAX_REQUEST_SIZE = 16 * 1024
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
FORMATOS_PERMITIDOS = {"png", "jpg", "svg"}
QR_RATE_LIMIT = os.getenv("QR_RATE_LIMIT", "10 per minute")


def crear_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_REQUEST_SIZE

    # En producción configurar QR_ALLOWED_ORIGINS con el dominio del frontend.
    origins_env = os.getenv("QR_ALLOWED_ORIGINS", "http://127.0.0.1:5500,http://localhost:5500")
    allowed_origins = [origin.strip() for origin in origins_env.split(",") if origin.strip()]
    CORS(app, resources={r"/api/*": {"origins": allowed_origins}})

    # Memoria local por defecto; REDIS_URL comparte límites entre instancias/workers.
    limiter = Limiter(key_func=get_remote_address, app=app, default_limits=[], storage_uri=os.getenv("REDIS_URL", "memory://"))

    @app.after_request
    def agregar_headers_seguridad(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault("Cache-Control", "no-store")
        return response

    @app.errorhandler(413)
    def solicitud_demasiado_grande(_error):
        return jsonify({"error": "La solicitud es demasiado grande."}), 413

    @app.errorhandler(429)
    def limite_de_solicitudes(_error):
        return jsonify({"error": "Hiciste demasiadas solicitudes. Esperá un minuto e intentá de nuevo."}), 429

    @app.get("/api/health")
    def health_check():
        return jsonify({"status": "ok"}), 200

    @app.post("/api/qr")
    @limiter.limit(QR_RATE_LIMIT)
    def crear_qr_endpoint():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Solicitud inválida. Enviá un JSON válido."}), 400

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
        if not isinstance(formato, str) or formato not in FORMATOS_PERMITIDOS:
            return jsonify({"error": "El formato solicitado no es válido."}), 400

        try:
            imagen = generar_qr(data, color, fondo, formato)
            nombre = nombre_desde_texto(data, formato)
            buffer = io.BytesIO()

            if formato == "svg":
                imagen.save(buffer)
                mimetype = "image/svg+xml"
            else:
                pillow_format = "JPEG" if formato == "jpg" else "PNG"
                imagen.save(buffer, format=pillow_format)
                mimetype = "image/jpeg" if formato == "jpg" else "image/png"

            buffer.seek(0)
            return send_file(
                buffer,
                mimetype=mimetype,
                download_name=nombre,
                as_attachment=True,
                max_age=0,
            )
        except Exception:
            app.logger.exception("Error interno al generar el QR")
            return jsonify({"error": "No se pudo generar el QR. Revisá los datos y el formato."}), 500

    return app


app = crear_app()


if __name__ == "__main__":
    debug_enabled = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    if os.getenv("FLASK_ENVIRONMENT", "production").lower() == "production" and debug_enabled:
        raise RuntimeError("FLASK_DEBUG no puede estar activo en producción.")
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=debug_enabled,
    )

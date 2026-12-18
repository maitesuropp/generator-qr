from qr_utils import generar_qr, nombre_desde_texto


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

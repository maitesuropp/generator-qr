import qrcode

import os
import qrcode

data = input("Texto o enlace: ").strip()
if not data:
    print("No ingresaste nada.")
    raise SystemExit(1)

carpeta = "qrs"
os.makedirs(carpeta, exist_ok=True)  # crea la carpeta si no existe

nombre = input("Nombre de archivo (Enter = qr.png): ").strip() or "qr.png"
if not nombre.lower().endswith(".png"):
    nombre += ".png"

ruta = os.path.join(carpeta, nombre)

qr = qrcode.QRCode(box_size=10, border=4)
qr.add_data(data)
qr.make(fit=True)
qr.make_image(fill_color="black", back_color="white").save(ruta)

print(f"Listo: {ruta}")

data = input("Texto o enlace: ").strip()
if not data:
    print("No ingresaste nada.")
    raise SystemExit(1)

nombre = input("Nombre de archivo (Enter = qr.png): ").strip() or "qr.png"
if not nombre.lower().endswith(".png"):
    nombre += ".png"

qr = qrcode.QRCode(box_size=10, border=4)
qr.add_data(data)
qr.make(fit=True)
img = qr.make_image(fill_color="black", back_color="white")
img.save(nombre)

print(f"Listo: {nombre}")
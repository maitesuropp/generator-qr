

# Generador de Códigos QR

Aplicación web para generar códigos QR personalizados a partir de texto o enlaces, con opciones de personalización visual y descarga en distintos formatos.

## Descripción

Este proyecto permite crear códigos QR de manera rápida y sencilla desde una interfaz web moderna. El frontend está desarrollado con React y Vite, mientras que la generación de los códigos QR se realiza mediante una API REST construida con Python y Flask.

El proyecto incorpora validaciones, configuración de colores, distintos formatos de salida y medidas de seguridad en el backend.

## Funcionalidades

- Generación de códigos QR a partir de texto o URL.
- Personalización del color del código y del fondo.
- Descarga de códigos QR en formato PNG, JPG y SVG.
- Validación de los datos ingresados.
- Comunicación entre frontend y backend mediante una API REST.
- Limitación de solicitudes por IP para reducir el abuso del servicio.
- Endpoint de salud para verificar el estado de la API.
- Manejo de errores y respuestas HTTP.
- Pruebas automatizadas para frontend y backend.

## Tecnologías utilizadas

### Frontend
- React
- Vite
- JavaScript
- HTML5
- CSS3
- Vitest
- React Testing Library

### Backend
- Python
- Flask
- Flask-CORS
- Flask-Limiter
- qrcode
- Pillow
- Pytest
- Gunicorn

## Estructura del proyecto

```text
generator-qr/
├── backend/
│   ├── app.py
│   ├── qr_utils.py
│   ├── validators.py
│   ├── requirements.txt
│   ├── .env.example
│   └── tests/
│       ├── conftest.py
│       ├── test_app.py
│       ├── test_qr_utils.py
│       └── test_validators.py
│
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── .env.example
│   ├── css/
│   ├── js/
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       └── styles.css
│
└── README.md
```

## Instalación y ejecución local

### Requisitos previos

- Python 3.13 o compatible.
- Node.js y npm.
- Git.

### 1. Clonar el repositorio

```bash
git clone https://github.com/maitesuropp/generator-qr.git
cd generator-qr
```

### 2. Configurar el backend

Desde la raíz del proyecto:

```bash
python -m venv .venv
```

Activar el entorno virtual en Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Ingresar a la carpeta del backend:

```bash
cd backend
pip install -r requirements.txt
```

Configurar las variables de entorno tomando como referencia el archivo `.env.example`.

Para desarrollo local, configurar el origen permitido del frontend:

```bash
QR_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Iniciar el servidor Flask:

```bash
python app.py
```

La API estará disponible en:

`http://127.0.0.1:5000`

Endpoint de salud:

`http://127.0.0.1:5000/api/health`

### 3. Configurar el frontend

Abrir una nueva terminal desde la raíz del proyecto:

```bash
cd frontend
npm install
```

Crear un archivo `.env` a partir de `.env.example` si se necesita configurar una URL específica para la API.

Para desarrollo local, el endpoint es:

```env
VITE_API_URL=http://127.0.0.1:5000/api/qr
```

Iniciar Vite:

```bash
npm run dev
```

Abrir en el navegador la dirección que indique Vite, normalmente:

`http://localhost:5173`

## Ejecución de pruebas

### Backend

Desde la carpeta `backend`:

```bash
pytest
```

### Frontend

Desde la carpeta `frontend`:

```bash
npm test
```

Para ejecutar Vitest una sola vez:

```bash
npm run test:run
```

## Seguridad

El backend incorpora medidas orientadas a mejorar la seguridad y estabilidad del servicio:

- Tamaño máximo de solicitud.
- Validación de datos y formatos.
- Configuración de orígenes permitidos mediante CORS.
- Limitación de solicitudes por IP.
- Headers HTTP de seguridad.
- Respuestas de error controladas.
- Generación de QR en memoria, sin necesidad de almacenar archivos temporales.
- Configuración de producción separada del modo debug.

## Capturas de pantalla

Las capturas de la interfaz y de la generación de códigos QR se incorporarán en esta sección.

## Demo online

Próximamente.

## Autor

Desarrollado como proyecto personal de programación.

## Licencia

Este proyecto no cuenta actualmente con una licencia de distribución especificada.


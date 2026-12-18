const API = "http://127.0.0.1:5000/api/qr";

let currentUrl = null;

const btn = document.getElementById("btn");
const input = document.getElementById("text");
const error = document.getElementById("error");
const result = document.getElementById("result");
const preview = document.getElementById("preview");
const download = document.getElementById("download");
const colorInput = document.getElementById("qr-color");
const colorValue = document.getElementById("color-value");
const backgroundInput = document.getElementById("qr-background");
const backgroundValue = document.getElementById("background-value");
const formatInput = document.getElementById("qr-format");
const formatNote = document.getElementById("format-note");
const colorOptions = document.getElementById("color-options");
const INPUT_STORAGE_KEY = "qr-generator-text";

// Recupera el texto ingresado anteriormente, incluso después de actualizar la página.
try {
    input.value = localStorage.getItem(INPUT_STORAGE_KEY) || "";
} catch (err) {
    // Si el navegador bloquea el almacenamiento local, el generador sigue funcionando.
}

colorInput.addEventListener("input", () => {
    colorValue.textContent = colorInput.value.toUpperCase();
});

backgroundInput.addEventListener("input", () => {
    backgroundValue.textContent = backgroundInput.value.toUpperCase();
});

formatInput.addEventListener("change", () => {
    limpiarQR();
    const svgSelected = formatInput.value === "svg";
    colorOptions.hidden = svgSelected;
    formatNote.hidden = !svgSelected;
});

btn.addEventListener("click", generarQR);
input.addEventListener("input", () => {
    limpiarQR();
    try {
        localStorage.setItem(INPUT_STORAGE_KEY, input.value);
    } catch (err) {
        // El guardado es opcional; no interrumpir el uso del generador.
    }
});

input.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        generarQR();
    }
});

function limpiarQR() {
    error.textContent = "";
    result.style.display = "none";
    preview.removeAttribute("src");
    download.removeAttribute("href");

    if (currentUrl) {
        URL.revokeObjectURL(currentUrl);
        currentUrl = null;
    }
}

async function generarQR() {
    const text = input.value.trim();

    error.textContent = "";

    if (!text) {
        error.textContent = "Ingresá un texto o enlace para continuar.";
        input.focus();
        return;
    }

    if (text.length > 2000 || /[\u0000-\u0008\u000B\u000C\u000E-\u001F]/.test(text)) {
        error.textContent = "El texto supera el límite o contiene caracteres no válidos.";
        input.focus();
        return;
    }

    if (/^www\./i.test(text)) {
        error.textContent = "Agregá http:// o https:// al inicio del enlace.";
        input.focus();
        return;
    }

    btn.disabled = true;
    btn.textContent = "Generando tu QR...";
    result.style.display = "none";

    try {
        const res = await fetch(API, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({\n                text,\n                color: formatInput.value === "svg" ? "#000000" : colorInput.value,\n                background: formatInput.value === "svg" ? "#ffffff" : backgroundInput.value,\n                format: formatInput.value\n            })
        });

        if (!res.ok) {
            const data = await res.json().catch(() => ({}));
            throw new Error(data.error || "No se pudo generar el QR.");
        }

        const blob = await res.blob();

        if (currentUrl) {
            URL.revokeObjectURL(currentUrl);
        }

        currentUrl = URL.createObjectURL(blob);
        preview.src = currentUrl;
        preview.style.display = "block";
        download.href = currentUrl;
        download.download = `qr.${formatInput.value}`;
        download.textContent = `Descargar QR en ${formatInput.value.toUpperCase()}`;
        result.style.display = "block";

        result.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });
    } catch (err) {
        error.textContent = err.message === "Failed to fetch"
            ? "No pudimos conectar con el servidor. Verificá que Python esté ejecutándose."
            : err.message;
    } finally {
        btn.disabled = false;
        btn.textContent = "Generar código QR";
    }
}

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

colorInput.addEventListener("input", () => {
    colorValue.textContent = colorInput.value.toUpperCase();
});

btn.addEventListener("click", generarQR);
input.addEventListener("input", limpiarQR);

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

    btn.disabled = true;
    btn.textContent = "Generando tu QR...";
    result.style.display = "none";

    try {
        const res = await fetch(API, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ text, color: colorInput.value })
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

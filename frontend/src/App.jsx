import { useEffect, useState } from "react";
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000/api/qr";
const INPUT_STORAGE_KEY = "qr-generator-text";
function readSavedText() { try { return localStorage.getItem(INPUT_STORAGE_KEY) || ""; } catch { return ""; } }

export default function App() {
  const [text, setText] = useState(readSavedText);
  const [color, setColor] = useState("#000000");
  const [background, setBackground] = useState("#ffffff");
  const [format, setFormat] = useState("png");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [qrUrl, setQrUrl] = useState("");

  useEffect(() => { try { localStorage.setItem(INPUT_STORAGE_KEY, text); } catch { /* Storage opcional. */ } }, [text]);
  useEffect(() => () => { if (qrUrl) URL.revokeObjectURL(qrUrl); }, [qrUrl]);
  function clearQr() { setError(""); if (qrUrl) URL.revokeObjectURL(qrUrl); setQrUrl(""); }

  async function generateQr(event) {
    event?.preventDefault();
    const cleanText = text.trim();
    setError("");
    if (!cleanText) { setError("Ingresá un texto o enlace para continuar."); return; }
    if (cleanText.length > 2000 || /[\u0000-\u0008\u000B\u000C\u000E-\u001F]/.test(cleanText)) {
      setError("El texto supera el límite o contiene caracteres no válidos."); return;
    }
    if (/^www\./i.test(cleanText)) { setError("Agregá http:// o https:// al inicio del enlace."); return; }
    setLoading(true); setQrUrl("");
    try {
      const response = await fetch(API, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: cleanText, color: format === "svg" ? "#000000" : color,
          background: format === "svg" ? "#ffffff" : background, format }) });
      if (!response.ok) { const data = await response.json().catch(() => ({})); throw new Error(data.error || "No se pudo generar el QR."); }
      setQrUrl(URL.createObjectURL(await response.blob()));
    } catch (err) {
      setError(err.message === "Failed to fetch" ? "No pudimos conectar con el servidor. Verificá que Python esté ejecutándose." : err.message);
    } finally { setLoading(false); }
  }
  const isSvg = format === "svg";
  return <>
    <header><div className="logo">QR</div></header>
    <main>
      <section className="hero"><h1>Tus enlaces,<br />en un <span>código QR.</span></h1>
        <p>Transformá cualquier enlace o texto en un código QR listo para compartir. Generá y descargá en segundos.</p>
      </section>
      <section className="generator"><form onSubmit={generateQr}>
        <label className="label" htmlFor="text">¿Qué querés convertir en QR?</label>
        <input type="text" id="text" placeholder="https://tu-pagina.com" autoComplete="off" maxLength={2000} value={text}
          aria-describedby="hint error" onChange={e => { setText(e.target.value); clearQr(); }} />
        <p className="hint" id="hint">Pegá un enlace o escribí cualquier texto.</p>
        {!isSvg && <div id="color-options">
          <label className="label color-label" htmlFor="qr-color">Color del código QR</label>
          <div className="color-picker"><input type="color" id="qr-color" value={color} aria-label="Elegir color del código QR" onChange={e => { setColor(e.target.value); clearQr(); }} /><span>{color.toUpperCase()}</span></div>
          <label className="label color-label" htmlFor="qr-background">Color de fondo</label>
          <div className="color-picker"><input type="color" id="qr-background" value={background} aria-label="Elegir color de fondo" onChange={e => { setBackground(e.target.value); clearQr(); }} /><span>{background.toUpperCase()}</span></div>
        </div>}
        {isSvg && <p className="format-note">SVG se descarga en blanco y negro. La personalización de colores está disponible en PNG y JPG.</p>}
        <label className="label color-label" htmlFor="qr-format">Formato de descarga</label>
        <select id="qr-format" value={format} onChange={e => { setFormat(e.target.value); clearQr(); }}>
          <option value="png">PNG (recomendado)</option><option value="jpg">JPG</option><option value="svg">SVG (vectorial)</option>
        </select>
        <button className="generate" id="btn" type="submit" disabled={loading}>{loading ? "Generando tu QR..." : "Generar código QR"}</button>
      </form>
      {error && <p id="error" role="alert">{error}</p>}
      {qrUrl && <div className="result" id="result"><h3>Tu código QR está listo</h3><p>Escanealo con tu celular o descargalo.</p>
        <div className="qr-container"><img id="preview" src={qrUrl} alt="Código QR generado" /></div><br />
        <a className="download" href={qrUrl} download={`qr.${format}`}>Descargar QR en {format.toUpperCase()}</a>
      </div>}</section>
    </main><footer>Herramienta de generación de códigos QR</footer>
  </>;
}
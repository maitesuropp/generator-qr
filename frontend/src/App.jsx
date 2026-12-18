import { useEffect, useState } from "react";
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000/api/qr";
const INPUT_STORAGE_KEY = "qr-generator-text";
function readSavedText() { try { return localStorage.getItem(INPUT_STORAGE_KEY) || ""; } catch { return ""; } }

export default function App() {
  const [type, setType] = useState("link");
  const [text, setText] = useState(readSavedText);
  const [ssid, setSsid] = useState("");
  const [password, setPassword] = useState("");
  const [security, setSecurity] = useState("WPA");
  const [phone, setPhone] = useState("");
  const [message, setMessage] = useState("");
  const [color, setColor] = useState("#000000");
  const [background, setBackground] = useState("#ffffff");
  const [format, setFormat] = useState("png");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [qrUrl, setQrUrl] = useState("");

  useEffect(() => { try { localStorage.setItem(INPUT_STORAGE_KEY, text); } catch { /* Storage opcional. */ } }, [text]);
  useEffect(() => () => { if (qrUrl) URL.revokeObjectURL(qrUrl); }, [qrUrl]);
  function clearQr() { setError(""); if (qrUrl) URL.revokeObjectURL(qrUrl); setQrUrl(""); }

  function cambiarTipo(nuevoTipo) { setType(nuevoTipo); clearQr(); }

  async function generateQr(event) {
    event?.preventDefault();
    setError("");
    const payload = { type, color: format === "svg" ? "#000000" : color, background: format === "svg" ? "#ffffff" : background, format };
    if (type === "text" || type === "link") payload.text = text.trim();
    if (type === "wifi") Object.assign(payload, { ssid: ssid.trim(), password, security });
    if (type === "whatsapp") Object.assign(payload, { phone, message });
    if (type === "text" || type === "link") {
      if (!payload.text) { setError("Ingresá un texto o enlace para continuar."); return; }
      if (payload.text.length > 2000 || /[\\u0000-\\u0008\\u000B\\u000C\\u000E-\\u001F]/.test(payload.text)) { setError("El texto supera el límite o contiene caracteres no válidos."); return; }
      if (type === "link" && !/^https?:\\/\\//i.test(payload.text)) { setError("Ingresá un enlace que comience con http:// o https://."); return; }
      if (/^www\\./i.test(payload.text)) { setError("Agregá http:// o https:// al inicio del enlace."); return; }
    }
    if (type === "wifi" && (!payload.ssid || (security === "WPA" && password.length < 8) || (security === "WEP" && password.length < 5))) { setError("Revisá el nombre de la red y la contraseña según su seguridad."); return; }
    if (type === "whatsapp" && phone.replace(/\\D/g, "").length < 8) { setError("Ingresá un número de WhatsApp con código de país."); return; }
    setLoading(true); setQrUrl("");
    try {
      const response = await fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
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
        <p>Transformá enlaces, texto, WiFi y WhatsApp en códigos QR personalizados.</p>
      </section>
      <section className="generator">
        <nav className="qr-types" aria-label="Tipo de código QR">
          <button type="button" aria-pressed={type === "link"} onClick={() => cambiarTipo("link")}>Enlace</button>
          <button type="button" aria-pressed={type === "text"} onClick={() => cambiarTipo("text")}>Texto</button>
          <button type="button" aria-pressed={type === "wifi"} onClick={() => cambiarTipo("wifi")}>WiFi</button>
          <button type="button" aria-pressed={type === "whatsapp"} onClick={() => cambiarTipo("whatsapp")}>WhatsApp</button>
        </nav>
        <form onSubmit={generateQr}>
          {(type === "text" || type === "link") && <>
            <label className="label" htmlFor="text">{type === "link" ? "Enlace" : "Texto"}</label>
            <input type="text" id="text" placeholder={type === "link" ? "https://tu-pagina.com" : "Escribí tu texto"} autoComplete="off" maxLength={2000} value={text} onChange={e => { setText(e.target.value); clearQr(); }} />
            <p className="hint">{type === "link" ? "Incluí http:// o https:// al inicio." : "El QR mostrará el texto que ingreses."}</p>
          </>}
          {type === "wifi" && <>
            <label className="label" htmlFor="ssid">Nombre de la red WiFi</label>
            <input id="ssid" value={ssid} maxLength={32} onChange={e => { setSsid(e.target.value); clearQr(); }} placeholder="Nombre de red" />
            <label className="label" htmlFor="security">Seguridad</label>
            <select id="security" value={security} onChange={e => { setSecurity(e.target.value); clearQr(); }}>
              <option value="WPA">WPA / WPA2</option><option value="WEP">WEP</option><option value="nopass">Red abierta (sin contraseña)</option>
            </select>
            {security !== "nopass" && <><label className="label" htmlFor="password">Contraseña WiFi</label><input id="password" type="password" value={password} onChange={e => { setPassword(e.target.value); clearQr(); }} /></>}
          </>}
          {type === "whatsapp" && <>
            <label className="label" htmlFor="phone">Número con código de país</label>
            <input id="phone" type="tel" value={phone} onChange={e => { setPhone(e.target.value); clearQr(); }} placeholder="+54 9 11 1234 5678" />
            <label className="label" htmlFor="message">Mensaje inicial (opcional)</label>
            <input id="message" value={message} maxLength={1000} onChange={e => { setMessage(e.target.value); clearQr(); }} placeholder="¡Hola!" />
          </>}
          <label className="label color-label" htmlFor="qr-color">Color del código QR</label>
          <div className="color-picker"><input type="color" id="qr-color" value={color} aria-label="Elegir color del código QR" onChange={e => { setColor(e.target.value); clearQr(); }} /><span>{color.toUpperCase()}</span></div>
          <label className="label color-label" htmlFor="qr-background">Color de fondo</label>
          <div className="color-picker"><input type="color" id="qr-background" value={background} aria-label="Elegir color de fondo" onChange={e => { setBackground(e.target.value); clearQr(); }} /><span>{background.toUpperCase()}</span></div>
          {isSvg && <p className="format-note">SVG se descarga en blanco y negro.</p>}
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
        </div>}
      </section>
    </main><footer>Herramienta de generación de códigos QR</footer>
  </>;
}

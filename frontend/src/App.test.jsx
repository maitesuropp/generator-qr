import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import App from "./App.jsx";

beforeEach(() => {
  global.fetch = vi.fn().mockResolvedValue({ ok: true, blob: async () => new Blob(["qr"], { type: "image/png" }) });
  global.URL.createObjectURL = vi.fn(() => "blob:qr-preview");
  global.URL.revokeObjectURL = vi.fn();
});
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("modalidades de generación QR", () => {
  it("muestra campos de enlace y valida URL", () => {
    render(<App />);
    expect(screen.getByLabelText("Enlace")).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Enlace"), { target: { value: "hola" } });
    fireEvent.click(screen.getByRole("button", { name: "Generar código QR" }));
    expect(screen.getByRole("alert")).toHaveTextContent("Ingresá un enlace");
  });

  it("cambia a texto y envía modalidad text", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Texto" }));
    fireEvent.change(screen.getByLabelText("Texto"), { target: { value: "Hola QR" } });
    fireEvent.click(screen.getByRole("button", { name: "Generar código QR" }));
    await waitFor(() => expect(global.fetch).toHaveBeenCalled());
    expect(JSON.parse(global.fetch.mock.calls[0][1].body)).toMatchObject({ type: "text", text: "Hola QR" });
  });

  it("muestra campos WiFi y envía los datos", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "WiFi" }));
    fireEvent.change(screen.getByLabelText("Nombre de la red WiFi"), { target: { value: "MiRed" } });
    fireEvent.change(screen.getByLabelText("Contraseña WiFi"), { target: { value: "clave1234" } });
    fireEvent.click(screen.getByRole("button", { name: "Generar código QR" }));
    await waitFor(() => expect(global.fetch).toHaveBeenCalled());
    expect(JSON.parse(global.fetch.mock.calls[0][1].body)).toMatchObject({ type: "wifi", ssid: "MiRed", password: "clave1234", security: "WPA" });
  });

  it("muestra WhatsApp y envía número y mensaje", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "WhatsApp" }));
    fireEvent.change(screen.getByLabelText("Número con código de país"), { target: { value: "+54 9 11 1234-5678" } });
    fireEvent.change(screen.getByLabelText("Mensaje inicial (opcional)"), { target: { value: "Hola" } });
    fireEvent.click(screen.getByRole("button", { name: "Generar código QR" }));
    await waitFor(() => expect(global.fetch).toHaveBeenCalled());
    expect(JSON.parse(global.fetch.mock.calls[0][1].body)).toMatchObject({ type: "whatsapp", phone: "+54 9 11 1234-5678", message: "Hola" });
  });
});

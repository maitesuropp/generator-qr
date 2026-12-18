import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "../App.jsx";
describe("Generador QR", () => {
  beforeEach(() => localStorage.clear());
  it("muestra formulario y opciones", () => {
    render(<App />);
    expect(screen.getByLabelText("¿Qué querés convertir en QR?")).toBeInTheDocument();
    expect(screen.getByLabelText("Formato de descarga")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Generar código QR" })).toBeInTheDocument();
  });
  it("valida el texto vacío", async () => {
    const user = userEvent.setup(); render(<App />);
    await user.click(screen.getByRole("button", { name: "Generar código QR" }));
    expect(screen.getByRole("alert")).toHaveTextContent("Ingresá un texto o enlace");
  });
  it("oculta controles de color para SVG", async () => {
    const user = userEvent.setup(); render(<App />);
    await user.selectOptions(screen.getByLabelText("Formato de descarga"), "svg");
    expect(screen.queryByLabelText("Elegir color del código QR")).not.toBeInTheDocument();
    expect(screen.getByText(/SVG se descarga en blanco y negro/)).toBeInTheDocument();
  });
});
const form = document.getElementById("loginForm");
const mensaje = document.getElementById("mensaje");
const enlaceRegistro = document.getElementById("enlaceRegistro");
const enlaceInicio = document.getElementById("enlaceInicio");
const nextParam = new URLSearchParams(window.location.search).get("next");
const esRutaSegura = (ruta) => typeof ruta === "string" && ruta.startsWith("/") && !ruta.startsWith("//");

if (esRutaSegura(nextParam)) {
  enlaceRegistro.href = `/acceso/registro?next=${encodeURIComponent(nextParam)}`;
  enlaceInicio.href = nextParam;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  mensaje.textContent = "";

  const payload = {
    identificador: document.getElementById("identificador").value.trim(),
    password: document.getElementById("password").value
  };
  if (esRutaSegura(nextParam)) payload.next = nextParam;

  const url = "/acceso/login";

  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) {
      mensaje.textContent = data.error || "No se pudo iniciar sesión";
      return;
    }
    window.location.href = data.destino || "/fleet/catalogo";
  } catch {
    mensaje.textContent = "Error de conexión con el servidor";
  }
});
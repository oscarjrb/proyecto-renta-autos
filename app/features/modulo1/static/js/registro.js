const form = document.getElementById("registroForm");
const mensaje = document.getElementById("mensaje");
const enlaceLogin = document.getElementById("enlaceLogin");
const enlaceInicio = document.getElementById("enlaceInicio");
const nextParam = new URLSearchParams(window.location.search).get("next");
const esRutaSegura = (ruta) => typeof ruta === "string" && ruta.startsWith("/") && !ruta.startsWith("//");

if (esRutaSegura(nextParam)) {
  enlaceLogin.href = `/acceso/login?next=${encodeURIComponent(nextParam)}`;
  enlaceInicio.href = nextParam;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  mensaje.textContent = "";

  const payload = {
    rtn: document.getElementById("rtn").value.trim(),
    primer_Nombre: document.getElementById("primer_Nombre").value.trim(),
    segundo_Nombre: document.getElementById("segundo_Nombre").value.trim() || null,
    primer_Apellido: document.getElementById("primer_Apellido").value.trim(),
    segundo_Apellido: document.getElementById("segundo_Apellido").value.trim() || null,
    genero: document.getElementById("genero").value,
    telefono: document.getElementById("telefono").value.trim(),
    correo: document.getElementById("correo").value.trim(),
    password: document.getElementById("password").value
  };
  if (esRutaSegura(nextParam)) payload.next = nextParam;

  const url = "/acceso/registro";

  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) {
      mensaje.textContent = data.error || "No se pudo completar el registro";
      return;
    }
    window.location.href = data.destino || "/fleet/catalogo";
  } catch {
    mensaje.textContent = "Error de conexión con el servidor";
  }
});
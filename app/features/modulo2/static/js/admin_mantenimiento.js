import { $, cargarDatos, peticion } from "./admin_vehiculos.js";

$("nuevoMantenimiento").addEventListener("click", () => {
  $("formMantenimiento").reset();
  $("errorMantenimiento").textContent = "";
  $("fechaServicio").min = new Date().toISOString().split("T")[0];
  $("modalMantenimiento").showModal();
});

$("formMantenimiento").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await peticion(`/admin/vehiculos/${$("vehiculoMantenimiento").value}/mantenimiento`, "PATCH");
    $("modalMantenimiento").close();
    $("formMantenimiento").reset();
    await cargarDatos();
    alert("Mantenimiento agendado correctamente.");
  } catch (error) {
    $("errorMantenimiento").textContent = error.message;
  }
});
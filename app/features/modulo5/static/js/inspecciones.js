document.addEventListener("DOMContentLoaded", () => {
  const filtroTipo = document.getElementById("filtro_tipo");
  if (filtroTipo) {
    filtroTipo.addEventListener("change", () => {
      filtroTipo.form.submit();
    });
  }

  document.querySelectorAll(".form-eliminar-inspeccion").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (!confirm("¿Seguro que deseas eliminar esta inspección?")) {
        e.preventDefault();
      }
    });
  });
});
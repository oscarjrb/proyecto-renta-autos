document.addEventListener("DOMContentLoaded", () => {
  const btnImprimir = document.getElementById("btnImprimirFactura");
  if (btnImprimir) {
    btnImprimir.addEventListener("click", () => {
      window.print();
    });
  }
});
function llenarModalDetalle(btn) {
  document.getElementById("detId").textContent = btn.dataset.id;
  document.getElementById("detEstado").textContent = btn.dataset.estado;
  document.getElementById("detCliente").textContent = btn.dataset.cliente;
  document.getElementById("detRtn").textContent = btn.dataset.rtn;
  document.getElementById("detVehiculo").textContent = btn.dataset.vehiculo;
  document.getElementById("detPlaca").textContent = btn.dataset.placa;
  document.getElementById("detInicio").textContent = btn.dataset.inicio;
  document.getElementById("detFin").textContent = btn.dataset.fin;
  document.getElementById("detSubtotal").textContent = btn.dataset.subtotal;
  document.getElementById("detDeposito").textContent = btn.dataset.deposito;

  const btnFactura = document.getElementById("detLinkFactura");
  if (!btnFactura) return;

  if (btn.dataset.estado === "Cancelado") {
    btnFactura.classList.add("d-none");
  } else {
    btnFactura.classList.remove("d-none");
    btnFactura.href = btn.dataset.urlFactura;
  }
}

async function cargarFormularioEdicion(btn, editBody) {
  document.getElementById("editModalId").textContent = btn.dataset.id;
  document.getElementById("editModalResumen").textContent = btn.dataset.resumen;
  editBody.innerHTML = '<div class="text-center py-4 text-muted">Cargando formulario...</div>';

  try {
    const resp = await fetch(btn.dataset.urlEditar, {
      headers: { "X-Requested-With": "XMLHttpRequest" }
    });
    editBody.innerHTML = resp.ok
      ? await resp.text()
      : '<div class="alert alert-danger mb-0">No se pudo cargar el formulario de edición.</div>';
  } catch (err) {
    editBody.innerHTML = '<div class="alert alert-danger mb-0">Error de conexión al cargar el formulario.</div>';
  }
}

function inicializarModalesListado() {
  const botonesDetalle = document.querySelectorAll(".btn-modal-detalle");
  botonesDetalle.forEach(function (btn) {
    btn.addEventListener("click", function () {
      llenarModalDetalle(btn);
    });
  });

  const editBody = document.getElementById("editModalBody");
  const botonesEditar = document.querySelectorAll(".btn-modal-editar");
  if (editBody && botonesEditar.length > 0) {
    botonesEditar.forEach(function (btn) {
      btn.addEventListener("click", function () {
        cargarFormularioEdicion(btn, editBody);
      });
    });
  }
}

document.addEventListener("DOMContentLoaded", inicializarModalesListado);
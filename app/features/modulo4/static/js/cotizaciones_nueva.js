const formCotizacion = document.getElementById("formCotizacion");

const urlCliente = formCotizacion ? formCotizacion.dataset.urlCliente : "";
const urlVehiculos = formCotizacion ? formCotizacion.dataset.urlVehiculos : "";
const urlLogin = formCotizacion ? formCotizacion.dataset.urlLogin : "";
let vehiculoPreseleccionadoId = formCotizacion
  ? (formCotizacion.dataset.vehiculoPreseleccionado || "").trim()
  : "";

const inputRtn = document.getElementById("rtn");
const rtnBloqueado = Boolean(inputRtn && inputRtn.dataset.bloqueado === "true");

let clienteActual = null;
let clienteValido = false;
let vehiculoSeleccionado = false;

function escaparTexto(texto) {
  return String(texto ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function formatearLempiras(numero) {
  return "L. " + Number(numero).toLocaleString("es-HN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
}

function crearAlerta(tipo, mensaje) {
  return '<div class="alert alert-' + tipo + ' py-2 mb-0">' + escaparTexto(mensaje) + "</div>";
}

function obtenerMensajeError(datos) {
  return (datos && datos.error) ? datos.error : "Revisa los datos ingresados.";
}

function actualizarBotonCalcular() {
  const btn = document.getElementById("btnCalcular");
  if (btn) btn.disabled = !(clienteValido && vehiculoSeleccionado);
}

async function pedirDatosJSON(url) {
  const respuesta = await fetch(url);
  if (respuesta.status === 401) {
    window.location.href = urlLogin;
    return null;
  }
  const datos = await respuesta.json();
  return { ok: respuesta.ok, datos: datos };
}

function mostrarCliente() {
  if (!clienteActual) return;

  const fechaDevolucion = document.getElementById("fin").value.slice(0, 10);
  const vence = clienteActual.licencia_vence;

  let problema = "";
  if (!vence) {
    problema = "No tiene licencia registrada.";
  } else if (fechaDevolucion && vence < fechaDevolucion) {
    problema = "La licencia vence el " + vence + ", antes de la devolución (" + fechaDevolucion + ").";
  }

  clienteValido = problema === "";
  document.getElementById("idCliente").value = clienteValido ? clienteActual.id : "";

  const tarjetaTexto = clienteActual.tarjeta ? "Tarjeta **** " + clienteActual.tarjeta : "Sin tarjeta registrada";
  let resumen =
    clienteActual.nombre +
    " | RTN " + clienteActual.rtn +
    " | Licencia hasta " + (vence || "N/D") +
    " | " + tarjetaTexto;
  if (clienteActual.exonerado) resumen += " | Exonerado de ISV";
  if (problema) resumen += " — " + problema;

  document.getElementById("infoCliente").innerHTML = crearAlerta(clienteValido ? "success" : "danger", resumen);
  actualizarBotonCalcular();
}

async function buscarCliente() {
  clienteActual = null;
  clienteValido = false;
  document.getElementById("idCliente").value = "";
  actualizarBotonCalcular();

  const rtn = inputRtn.value.trim();
  const contenedor = document.getElementById("infoCliente");
  if (!rtn) {
    contenedor.innerHTML = crearAlerta("warning", "Ingresa el RTN del cliente.");
    return;
  }

  try {
    const resultado = await pedirDatosJSON(urlCliente + "?rtn=" + encodeURIComponent(rtn));
    if (!resultado) return;
    if (!resultado.ok) {
      contenedor.innerHTML = crearAlerta("danger", obtenerMensajeError(resultado.datos));
      return;
    }
    clienteActual = resultado.datos;
    mostrarCliente();
  } catch (error) {
    contenedor.innerHTML = crearAlerta("danger", "No se pudo consultar el cliente. Revisa la conexión.");
  }
}

function elegirVehiculo(radio) {
  radio.checked = true;
  document.getElementById("idVehiculo").value = radio.value;
  vehiculoSeleccionado = true;
  actualizarBotonCalcular();
}

function seleccionarVehiculoPorId(idBuscado) {
  const lista = document.getElementById("listaVehiculos");
  const radio = lista.querySelector('input[name="vehiculo_radio"][value="' + CSS.escape(String(idBuscado)) + '"]');
  if (!radio) return false;
  elegirVehiculo(radio);
  return true;
}

function prepararEventosTarjetasVehiculos() {
  const lista = document.getElementById("listaVehiculos");
  lista.querySelectorAll('input[name="vehiculo_radio"]').forEach(function (radio) {
    radio.addEventListener("change", function () {
      elegirVehiculo(radio);
    });
  });

  if (vehiculoPreseleccionadoId && !seleccionarVehiculoPorId(vehiculoPreseleccionadoId)) {
    lista.insertAdjacentHTML(
      "afterbegin",
      '<div class="col-12">' +
        crearAlerta(
          "warning",
          "El vehículo #" + vehiculoPreseleccionadoId + " del catálogo no está disponible para esas fechas o categoría; selecciona otro de la lista."
        ) +
      "</div>"
    );
  }
}

async function buscarVehiculos() {
  vehiculoSeleccionado = false;
  document.getElementById("idVehiculo").value = "";
  actualizarBotonCalcular();

  const lista = document.getElementById("listaVehiculos");
  const inicio = document.getElementById("inicio").value;
  const fin = document.getElementById("fin").value;
  const categoria = document.getElementById("categoriaVehiculo").value;

  if (!inicio || !fin) {
    lista.innerHTML = '<div class="col-12">' + crearAlerta("warning", "Elige la salida y la devolución.") + "</div>";
    return;
  }

  try {
    let url = urlVehiculos + "?inicio=" + encodeURIComponent(inicio) + "&fin=" + encodeURIComponent(fin);
    if (categoria) url += "&categoria=" + encodeURIComponent(categoria);

    const resultado = await pedirDatosJSON(url);
    if (!resultado) return;
    if (!resultado.ok) {
      lista.innerHTML = '<div class="col-12">' + crearAlerta("danger", obtenerMensajeError(resultado.datos)) + "</div>";
      return;
    }

    const vehiculos = resultado.datos.vehiculos;
    if (!vehiculos || vehiculos.length === 0) {
      lista.innerHTML = '<div class="col-12">' + crearAlerta("warning", "No hay vehículos disponibles con ese filtro.") + "</div>";
      return;
    }

    lista.innerHTML = vehiculos.map(function (v) {
      return (
        '<div class="col-md-6 col-lg-4">' +
          '<label class="card h-100 opcion-vehiculo">' +
            '<input type="radio" class="d-none" name="vehiculo_radio" value="' + escaparTexto(v.id) + '">' +
            '<div class="card-body">' +
              '<div class="fw-semibold">' + escaparTexto(v.descripcion) + "</div>" +
              '<div class="text-muted small">' +
                escaparTexto(v.categoria) + " | " + escaparTexto(v.placa) + " | " +
                escaparTexto(v.color) + " | " + escaparTexto(v.transmision) + " | " +
                escaparTexto(v.pasajeros) + " pasajeros" +
              "</div>" +
              '<div class="small">' + escaparTexto(v.gama) + " | " + escaparTexto(v.sucursal) + "</div>" +
              '<div class="mt-2 fw-bold">' + formatearLempiras(v.tarifa_dia) + ' <span class="fw-normal text-muted">/ día</span></div>' +
              '<div class="small text-muted">Depósito: ' + formatearLempiras(v.deposito) + "</div>" +
            "</div>" +
          "</label>" +
        "</div>"
      );
    }).join("");

    prepararEventosTarjetasVehiculos();
  } catch (error) {
    lista.innerHTML = '<div class="col-12">' + crearAlerta("danger", "No se pudo consultar la disponibilidad.") + "</div>";
  }
}

function manejarCambioFechas() {
  vehiculoSeleccionado = false;
  document.getElementById("idVehiculo").value = "";
  document.getElementById("listaVehiculos").innerHTML = "";

  const inicioVal = document.getElementById("inicio").value;
  if (inicioVal) document.getElementById("fin").min = inicioVal;

  mostrarCliente();
  actualizarBotonCalcular();
}

function manejarCambioCategoria() {
  if (document.getElementById("listaVehiculos").innerHTML.trim() !== "") buscarVehiculos();
}

function limpiarPreseleccion() {
  vehiculoPreseleccionadoId = "";
  const aviso = document.getElementById("avisoPreseleccion");
  if (aviso) aviso.remove();
}

document.addEventListener("DOMContentLoaded", function () {
  if (!formCotizacion) return;

  const btnLimpiarPreseleccion = document.getElementById("btnLimpiarPreseleccion");
  if (btnLimpiarPreseleccion) {
    btnLimpiarPreseleccion.addEventListener("click", limpiarPreseleccion);
  }

  const ahoraLocal = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16);
  document.getElementById("inicio").min = ahoraLocal;

  document.getElementById("inicio").addEventListener("change", manejarCambioFechas);
  document.getElementById("fin").addEventListener("change", manejarCambioFechas);
  document.getElementById("categoriaVehiculo").addEventListener("change", manejarCambioCategoria);
  document.getElementById("btnVehiculos").addEventListener("click", buscarVehiculos);

  if (!rtnBloqueado) {
    document.getElementById("btnBuscarCliente").addEventListener("click", buscarCliente);
    inputRtn.addEventListener("keydown", function (evento) {
      if (evento.key === "Enter") {
        evento.preventDefault();
        buscarCliente();
      }
    });
  } else if (inputRtn.value.trim()) {
    buscarCliente();
  }
});
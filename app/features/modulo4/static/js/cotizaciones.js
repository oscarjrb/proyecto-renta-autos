(function () {
  const form = document.getElementById("formCotizacion");
  if (!form) return;

  const urlCliente = form.dataset.urlCliente;
  const urlVehiculos = form.dataset.urlVehiculos;
  const urlLogin = form.dataset.urlLogin;

  const inputRtn = document.getElementById("rtn");
  const rtnBloqueado = inputRtn && inputRtn.dataset.bloqueado === "true";

  let clienteActual = null;
  let clienteValido = false;
  let vehiculoSeleccionado = false;

  function escaparTexto(texto) {
    return String(texto)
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
    document.getElementById("btnCalcular").disabled = !(clienteValido && vehiculoSeleccionado);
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

    const tarjetaTexto = clienteActual.tarjeta
      ? "Tarjeta **** " + clienteActual.tarjeta
      : "Sin tarjeta registrada";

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

  function prepararEventosTarjetasVehiculos() {
    const lista = document.getElementById("listaVehiculos");
    const radios = lista.querySelectorAll('input[name="vehiculo_radio"]');

    radios.forEach(function (radio) {
      radio.addEventListener("change", function () {
        lista.querySelectorAll(".opcion-vehiculo").forEach(function (tarjeta) {
          tarjeta.classList.remove("seleccionada");
        });
        const tarjetaElegida = radio.closest(".opcion-vehiculo");
        if (tarjetaElegida) tarjetaElegida.classList.add("seleccionada");

        document.getElementById("idVehiculo").value = radio.value;
        vehiculoSeleccionado = true;
        actualizarBotonCalcular();
      });
    });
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
      let url =
        urlVehiculos +
        "?inicio=" + encodeURIComponent(inicio) +
        "&fin=" + encodeURIComponent(fin);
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

      let htmlTarjetas = "";
      vehiculos.forEach(function (v) {
        htmlTarjetas +=
          '<div class="col-md-6 col-lg-4">' +
            '<label class="card h-100 opcion-vehiculo">' +
              '<input type="radio" class="d-none" name="vehiculo_radio" value="' + escaparTexto(v.id) + '">' +
              '<div class="card-body">' +
                '<div class="fw-semibold">' + escaparTexto(v.descripcion) + "</div>" +
                '<div class="text-muted small">' +
                  escaparTexto(v.categoria) + " | " +
                  escaparTexto(v.placa) + " | " +
                  escaparTexto(v.color) + " | " +
                  escaparTexto(v.transmision) + " | " +
                  escaparTexto(v.pasajeros) + " pasajeros" +
                "</div>" +
                '<div class="small">' + escaparTexto(v.gama) + " | " + escaparTexto(v.sucursal) + "</div>" +
                '<div class="mt-2 fw-bold">' + formatearLempiras(v.tarifa_dia) + ' <span class="fw-normal text-muted">/ día</span></div>' +
                '<div class="small text-muted">Depósito: ' + formatearLempiras(v.deposito) + "</div>" +
              "</div>" +
            "</label>" +
          "</div>";
      });

      lista.innerHTML = htmlTarjetas;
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
    const lista = document.getElementById("listaVehiculos");
    if (lista.innerHTML.trim() !== "") buscarVehiculos();
  }

  const ahoraLocal = new Date(Date.now() - new Date().getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16);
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
})();
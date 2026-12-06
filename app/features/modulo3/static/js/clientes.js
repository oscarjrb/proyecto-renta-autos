const API_URL = "/costumers";
const $ = (id) => document.getElementById(id);

// Lo define clientes.html: el asesor puede crear y editar, pero no eliminar
const PUEDE_ELIMINAR = window.PUEDE_ELIMINAR === true;

// Evita que un texto de la BD se interprete como HTML
const esc = (texto) => String(texto ?? "")
  .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;").replaceAll("'", "&#39;");

function mostrarMensaje(idBox, texto, tipo = "ok") {
  const box = $(idBox);
  box.className = `msg ${tipo}`;
  box.textContent = texto;
}

async function cargarCatalogos() {
  const res = await fetch(`${API_URL}/catalogos`);
  const cat = await res.json();
  const opciones = (lista) => lista.map((o) => `<option value="${o.id}">${esc(o.nombre)}</option>`).join("");
  document.querySelectorAll(".sel-bancos").forEach((s) => (s.innerHTML = opciones(cat.bancos)));
  document.querySelectorAll(".sel-marcas").forEach((s) => (s.innerHTML = opciones(cat.marcas)));
  document.querySelectorAll(".sel-tipos").forEach((s) => (s.innerHTML = opciones(cat.tipos_tarjeta)));
  ["", "edit_"].forEach((prefijo) => {
    $(`${prefijo}categorias`).innerHTML = cat.categorias_licencia
      .map((c) => `<label><input type="checkbox" value="${c.id}" /> ${esc(c.nombre)}</label>`)
      .join("");
  });
}

function leerLicencia(prefijo) {
  const numero = $(`${prefijo}numero_Licencia`).value.trim();
  const fecha = $(`${prefijo}fecha_Vencimiento`).value;
  const categorias = [...$(`${prefijo}categorias`).querySelectorAll("input:checked")].map((c) => Number(c.value));
  if (!numero && !fecha && categorias.length === 0) return null;
  if (!numero || !fecha || categorias.length === 0) {
    return "Para la licencia llena el número, la fecha de vencimiento y al menos una categoría.";
  }
  return { numero_Licencia: numero, fecha_Vencimiento: fecha, categorias };
}

function leerTarjeta(prefijo) {
  const numero = $(`${prefijo}numero_Tarjeta`).value.replace(/\D/g, "");
  if (!numero) return null;
  if (numero.length < 13 || numero.length > 19) return "El número de tarjeta debe tener entre 13 y 19 dígitos.";
  return {
    numero_Tarjeta: numero,
    id_Banco: Number($(`${prefijo}id_Banco`).value),
    id_Marca_Tarjeta: Number($(`${prefijo}id_Marca_Tarjeta`).value),
    id_Tipo_Tarjeta: Number($(`${prefijo}id_Tipo_Tarjeta`).value),
    es_Principal: $(`${prefijo}es_Principal`).checked,
  };
}

function leerFormulario(prefijo = "") {
  const licencia = leerLicencia(prefijo);
  const tarjeta = leerTarjeta(prefijo);
  if (typeof licencia === "string") throw new Error(licencia);
  if (typeof tarjeta === "string") throw new Error(tarjeta);
  return {
    licencia: licencia || undefined,
    tarjeta: tarjeta || undefined,
    codigo_Registro_SAG: $(`${prefijo}codigo_Registro_SAG`).value || null,
    id_Tipo_Cliente: Number($(`${prefijo}id_Tipo_Cliente`).value),
    id_Estado_Cliente: Number($(`${prefijo}id_Estado_Cliente`).value),
    rtn: $(`${prefijo}rtn`).value,
    primer_Nombre: $(`${prefijo}primer_Nombre`).value,
    segundo_Nombre: $(`${prefijo}segundo_Nombre`).value || null,
    primer_Apellido: $(`${prefijo}primer_Apellido`).value,
    segundo_Apellido: $(`${prefijo}segundo_Apellido`).value || null,
    genero: $(`${prefijo}genero`).value,
    telefono: $(`${prefijo}telefono`).value,
    correo: $(`${prefijo}correo`).value,
    es_Exonerado: $(`${prefijo}es_Exonerado`).value === "true",
    codigo_Constancia_Exonerado: $(`${prefijo}codigo_Constancia_Exonerado`).value || null,
  };
}

function renderizarFila(c) {
  const nombre = [c.primer_Nombre, c.segundo_Nombre, c.primer_Apellido, c.segundo_Apellido]
    .filter(Boolean)
    .join(" ");
  return `
    <tr>
      <td>${c.id_Cliente}</td>
      <td>${esc(nombre)}</td>
      <td>${esc(c.rtn)}</td>
      <td>${esc(c.tipo_cliente)}</td>
      <td>${esc(c.estado_cliente)}</td>
      <td>${esc(c.telefono)}</td>
      <td>${esc(c.correo)}</td>
      <td>
        <button type="button" class="btn-edit" data-id="${c.id_Cliente}">Editar</button>
        ${PUEDE_ELIMINAR ? `<button type="button" class="btn-del" data-id="${c.id_Cliente}">Eliminar</button>` : ""}
      </td>
    </tr>
  `;
}

async function cargarClientes() {
  $("resultadoBusqueda").textContent = "";
  try {
    const res = await fetch(`${API_URL}/`);
    const data = await res.json();
    $("tablaClientes").innerHTML = (Array.isArray(data) ? data : []).map(renderizarFila).join("");
  } catch (err) {
    console.error(err);
  }
}

async function buscarCliente() {
  const id = $("buscarId").value;
  if (!id) return;
  try {
    const res = await fetch(`${API_URL}/${id}`);
    const data = await res.json();
    if (!res.ok) {
      mostrarMensaje("resultadoBusqueda", data.error || "Cliente no encontrado", "err");
      return;
    }
    mostrarMensaje("resultadoBusqueda", `Cliente #${data.id_Cliente} encontrado.`, "ok");
    $("tablaClientes").innerHTML = renderizarFila(data);
  } catch (err) {
    mostrarMensaje("resultadoBusqueda", "Error al consultar el cliente.", "err");
  }
}

function renderizarTarjetas(cliente) {
  const caja = $("edit_listaTarjetas");
  if (!cliente.tarjetas.length) {
    caja.innerHTML = "<p>El cliente no tiene tarjetas registradas.</p>";
    return;
  }
  caja.innerHTML = cliente.tarjetas.map((t) => `
    <div class="tarjeta-item">
      <span>${esc(t.nombre_Marca_Tarjeta)} ${esc(t.nombre_Tipo_Tarjeta)} **** ${esc(t.ultimos_Digitos)}
        (${esc(t.nombre_Banco)})${t.es_Principal ? " <strong>Principal</strong>" : ""}</span>
      ${PUEDE_ELIMINAR ? `<button type="button" class="btn-del btn-del-tarjeta" data-id="${t.id_Tarjeta}">Eliminar</button>` : ""}
    </div>
  `).join("");
}

function llenarLicencia(licencia) {
  $("edit_numero_Licencia").value = licencia ? licencia.numero_Licencia : "";
  $("edit_fecha_Vencimiento").value = licencia ? licencia.fecha_Vencimiento : "";
  const marcadas = licencia ? licencia.categorias.map((c) => c.id) : [];
  $("edit_categorias").querySelectorAll("input").forEach((c) => (c.checked = marcadas.includes(Number(c.value))));
}

function limpiarTarjetaNueva(prefijo) {
  $(`${prefijo}numero_Tarjeta`).value = "";
  $(`${prefijo}es_Principal`).checked = true;
}

async function editarCliente(id) {
  $("mensajeEditar").textContent = "";
  const res = await fetch(`${API_URL}/${id}`);
  if (!res.ok) return;
  const cliente = await res.json();

  $("edit_id_Cliente").value = cliente.id_Cliente;
  $("edit_id_label").textContent = cliente.id_Cliente;
  $("edit_id_Tipo_Cliente").value = cliente.id_Tipo_Cliente || 1;
  $("edit_id_Estado_Cliente").value = cliente.id_Estado_Cliente || 1;
  $("edit_rtn").value = cliente.rtn || "";
  $("edit_primer_Nombre").value = cliente.primer_Nombre || "";
  $("edit_segundo_Nombre").value = cliente.segundo_Nombre || "";
  $("edit_primer_Apellido").value = cliente.primer_Apellido || "";
  $("edit_segundo_Apellido").value = cliente.segundo_Apellido || "";
  $("edit_genero").value = cliente.genero || "M";
  $("edit_telefono").value = cliente.telefono || "";
  $("edit_correo").value = cliente.correo || "";
  $("edit_es_Exonerado").value = String(Boolean(cliente.es_Exonerado));
  $("edit_codigo_Constancia_Exonerado").value = cliente.codigo_Constancia_Exonerado || "";
  $("edit_codigo_Registro_SAG").value = cliente.codigo_Registro_SAG || "";
  llenarLicencia(cliente.licencia);
  renderizarTarjetas(cliente);
  limpiarTarjetaNueva("edit_");

  const card = $("cardEditar");
  card.style.display = "block";
  card.scrollIntoView({ behavior: "smooth" });
}

function cerrarEdicion() {
  $("cardEditar").style.display = "none";
  $("mensajeEditar").textContent = "";
}

async function eliminarTarjeta(idTarjeta) {
  const idCliente = $("edit_id_Cliente").value;
  if (!confirm("¿Eliminar esta tarjeta?")) return;
  const res = await fetch(`${API_URL}/${idCliente}/tarjetas/${idTarjeta}`, { method: "DELETE" });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    mostrarMensaje("mensajeEditar", data.error || "No se pudo eliminar la tarjeta.", "err");
    return;
  }
  await editarCliente(Number(idCliente));
  mostrarMensaje("mensajeEditar", "Tarjeta eliminada.", "ok");
}

async function eliminarCliente(id) {
  if (!confirm(`¿Seguro que deseas eliminar al cliente #${id}?`)) return;
  try {
    const res = await fetch(`${API_URL}/${id}`, { method: "DELETE" });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      mostrarMensaje("resultadoBusqueda", data.error || "No se pudo eliminar el cliente.", "err");
      return;
    }
    mostrarMensaje("resultadoBusqueda", `Cliente #${id} eliminado.`, "ok");
    cargarClientes();
  } catch (err) {
    mostrarMensaje("resultadoBusqueda", "Error de conexión al eliminar.", "err");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  $("btnCerrarEdicion").addEventListener("click", cerrarEdicion);
  $("btnBuscarClienteId").addEventListener("click", buscarCliente);
  $("btnVerTodosClientes").addEventListener("click", cargarClientes);

  $("tablaClientes").addEventListener("click", (e) => {
    const btnEdit = e.target.closest(".btn-edit");
    const btnDel = e.target.closest(".btn-del");
    if (btnEdit) editarCliente(Number(btnEdit.dataset.id));
    if (btnDel) eliminarCliente(Number(btnDel.dataset.id));
  });

  $("formEditar").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("edit_id_Cliente").value;
    let datos;
    try {
      datos = leerFormulario("edit_");
    } catch (err) {
      mostrarMensaje("mensajeEditar", err.message, "err");
      return;
    }
    try {
      const res = await fetch(`${API_URL}/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(datos),
      });
      const data = await res.json();
      if (!res.ok) {
        mostrarMensaje("mensajeEditar", data.error || "Error al actualizar cliente", "err");
        return;
      }
      mostrarMensaje("mensajeEditar", "Cliente actualizado correctamente.", "ok");
      renderizarTarjetas(data);
      limpiarTarjetaNueva("edit_");
      cargarClientes();
    } catch (err) {
      mostrarMensaje("mensajeEditar", "Error de conexión con el servidor.", "err");
    }
  });

  $("formCliente").addEventListener("submit", async (e) => {
    e.preventDefault();
    let datos;
    try {
      datos = leerFormulario("");
    } catch (err) {
      mostrarMensaje("mensajeForm", err.message, "err");
      return;
    }
    try {
      const res = await fetch(`${API_URL}/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(datos),
      });
      const data = await res.json();
      if (!res.ok) {
        mostrarMensaje("mensajeForm", data.error || "Error al guardar cliente", "err");
        return;
      }
      mostrarMensaje("mensajeForm", "Cliente registrado correctamente.", "ok");
      e.target.reset();
      cargarClientes();
    } catch (err) {
      mostrarMensaje("mensajeForm", "Error de conexión con el servidor.", "err");
    }
  });

  $("edit_listaTarjetas").addEventListener("click", (e) => {
    const btn = e.target.closest(".btn-del-tarjeta");
    if (btn) eliminarTarjeta(Number(btn.dataset.id));
  });

  cargarCatalogos();
  cargarClientes();
});
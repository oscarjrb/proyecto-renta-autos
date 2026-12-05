const API_URL = "/costumers";
const $ = (id) => document.getElementById(id);
let clientesCache = [];

// Evita que un texto de la BD se interprete como HTML
const esc = (texto) => String(texto ?? "")
  .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;").replaceAll("'", "&#39;");

function mostrarMensaje(idBox, texto, tipo = "ok") {
  const box = $(idBox);
  box.className = `msg ${tipo}`;
  box.textContent = texto;
}

function leerFormulario(prefijo = "") {
  return {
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
        <button type="button" class="btn-del" data-id="${c.id_Cliente}">Eliminar</button>
      </td>
    </tr>
  `;
}

async function cargarClientes() {
  $("resultadoBusqueda").textContent = "";
  try {
    const res = await fetch(`${API_URL}/`);
    const data = await res.json();
    clientesCache = Array.isArray(data) ? data : [];
    $("tablaClientes").innerHTML = clientesCache.map(renderizarFila).join("");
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
    clientesCache = [data];
    mostrarMensaje("resultadoBusqueda", `Cliente #${data.id_Cliente} encontrado.`, "ok");
    $("tablaClientes").innerHTML = renderizarFila(data);
  } catch (err) {
    mostrarMensaje("resultadoBusqueda", "Error al consultar el cliente.", "err");
  }
}

async function editarCliente(id) {
  $("mensajeEditar").textContent = "";
  let cliente = clientesCache.find((item) => item.id_Cliente === id);
  if (!cliente) {
    const res = await fetch(`${API_URL}/${id}`);
    if (res.ok) cliente = await res.json();
  }
  if (!cliente) return;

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

  const card = $("cardEditar");
  card.style.display = "block";
  card.scrollIntoView({ behavior: "smooth" });
}

function cerrarEdicion() {
  $("cardEditar").style.display = "none";
  $("mensajeEditar").textContent = "";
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
    try {
      const res = await fetch(`${API_URL}/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(leerFormulario("edit_")),
      });
      const data = await res.json();
      if (!res.ok) {
        mostrarMensaje("mensajeEditar", data.error || "Error al actualizar cliente", "err");
        return;
      }
      mostrarMensaje("mensajeEditar", "Cliente actualizado correctamente.", "ok");
      cargarClientes();
    } catch (err) {
      mostrarMensaje("mensajeEditar", "Error de conexión con el servidor.", "err");
    }
  });

  $("formCliente").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_URL}/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(leerFormulario("")),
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

  cargarClientes();
});
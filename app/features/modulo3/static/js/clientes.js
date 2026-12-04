const API_URL = "/costumers";
let clientesCache = [];

function renderizarFila(c) {
  const nombre = [c.primer_Nombre, c.segundo_Nombre, c.primer_Apellido, c.segundo_Apellido]
    .filter(Boolean)
    .join(" ");
  return `
    <tr>
      <td>${c.id_Cliente}</td>
      <td>${nombre}</td>
      <td>${c.rtn || "-"}</td>
      <td>${c.tipo_cliente || c.id_Tipo_Cliente}</td>
      <td>${c.estado_cliente || c.id_Estado_Cliente}</td>
      <td>${c.telefono || "-"}</td>
      <td>${c.correo || "-"}</td>
      <td>
        <button type="button" class="btn-edit" data-id="${c.id_Cliente}">Editar</button>
        <button type="button" class="btn-del" data-id="${c.id_Cliente}">Eliminar</button>
      </td>
    </tr>
  `;
}

async function cargarClientes() {
  document.getElementById("resultadoBusqueda").textContent = "";
  try {
    const res = await fetch(`${API_URL}/`);
    const data = await res.json();
    clientesCache = Array.isArray(data) ? data : [];
    const tbody = document.getElementById("tablaClientes");
    tbody.innerHTML = clientesCache.map(renderizarFila).join("");
  } catch (err) {
    console.error(err);
  }
}

async function buscarCliente() {
  const id = document.getElementById("buscarId").value;
  const box = document.getElementById("resultadoBusqueda");
  if (!id) return;

  try {
    const res = await fetch(`${API_URL}/${id}`);
    const data = await res.json();
    if (!res.ok) {
      box.className = "msg err";
      box.textContent = data.error || "Cliente no encontrado";
      return;
    }
    clientesCache = [data];
    box.className = "msg ok";
    box.textContent = `Cliente #${data.id_Cliente} encontrado.`;
    document.getElementById("tablaClientes").innerHTML = renderizarFila(data);
  } catch (err) {
    box.className = "msg err";
    box.textContent = "Error al consultar el cliente.";
  }
}

async function editarCliente(id) {
  const msgEdit = document.getElementById("mensajeEditar");
  msgEdit.textContent = "";
  let cliente = clientesCache.find((item) => item.id_Cliente === id);

  if (!cliente) {
    const res = await fetch(`${API_URL}/${id}`);
    if (res.ok) cliente = await res.json();
  }
  if (!cliente) return;

  document.getElementById("edit_id_Cliente").value = cliente.id_Cliente;
  document.getElementById("edit_id_label").textContent = cliente.id_Cliente;
  document.getElementById("edit_id_Tipo_Cliente").value = cliente.id_Tipo_Cliente || 1;
  document.getElementById("edit_id_Estado_Cliente").value = cliente.id_Estado_Cliente || 1;
  document.getElementById("edit_rtn").value = cliente.rtn || "";
  document.getElementById("edit_primer_Nombre").value = cliente.primer_Nombre || "";
  document.getElementById("edit_segundo_Nombre").value = cliente.segundo_Nombre || "";
  document.getElementById("edit_primer_Apellido").value = cliente.primer_Apellido || "";
  document.getElementById("edit_segundo_Apellido").value = cliente.segundo_Apellido || "";
  document.getElementById("edit_genero").value = cliente.genero || "M";
  document.getElementById("edit_telefono").value = cliente.telefono || "";
  document.getElementById("edit_correo").value = cliente.correo || "";
  document.getElementById("edit_es_Exonerado").value = String(Boolean(cliente.es_Exonerado));

  const card = document.getElementById("cardEditar");
  card.style.display = "block";
  card.scrollIntoView({ behavior: "smooth" });
}

function cerrarEdicion() {
  document.getElementById("cardEditar").style.display = "none";
  document.getElementById("mensajeEditar").textContent = "";
}

async function eliminarCliente(id) {
  if (!confirm(`¿Seguro que deseas eliminar al cliente #${id}?`)) return;
  const msg = document.getElementById("resultadoBusqueda");

  try {
    const res = await fetch(`${API_URL}/${id}`, { method: "DELETE" });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      msg.className = "msg err";
      msg.textContent = data.error || "No se pudo eliminar el cliente.";
      return;
    }
    msg.className = "msg ok";
    msg.textContent = `Cliente #${id} eliminado.`;
    cargarClientes();
  } catch (err) {
    msg.className = "msg err";
    msg.textContent = "Error de conexión al eliminar.";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("btnCerrarEdicion").addEventListener("click", cerrarEdicion);
  document.getElementById("btnBuscarClienteId").addEventListener("click", buscarCliente);
  document.getElementById("btnVerTodosClientes").addEventListener("click", cargarClientes);

  document.getElementById("tablaClientes").addEventListener("click", (e) => {
    const btnEdit = e.target.closest(".btn-edit");
    const btnDel = e.target.closest(".btn-del");
    if (btnEdit) editarCliente(Number(btnEdit.dataset.id));
    if (btnDel) eliminarCliente(Number(btnDel.dataset.id));
  });

  document.getElementById("formEditar").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = document.getElementById("edit_id_Cliente").value;
    const msg = document.getElementById("mensajeEditar");

    const payload = {
      id_Usuario: null,
      id_Tipo_Cliente: Number(document.getElementById("edit_id_Tipo_Cliente").value),
      id_Estado_Cliente: Number(document.getElementById("edit_id_Estado_Cliente").value),
      rtn: document.getElementById("edit_rtn").value,
      primer_Nombre: document.getElementById("edit_primer_Nombre").value,
      segundo_Nombre: document.getElementById("edit_segundo_Nombre").value || null,
      primer_Apellido: document.getElementById("edit_primer_Apellido").value,
      segundo_Apellido: document.getElementById("edit_segundo_Apellido").value || null,
      genero: document.getElementById("edit_genero").value,
      telefono: document.getElementById("edit_telefono").value,
      correo: document.getElementById("edit_correo").value,
      es_Exonerado: document.getElementById("edit_es_Exonerado").value === "true"
    };

    try {
      const res = await fetch(`${API_URL}/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (!res.ok) {
        msg.className = "msg err";
        msg.textContent = data.error || "Error al actualizar cliente";
        return;
      }
      msg.className = "msg ok";
      msg.textContent = "Cliente actualizado correctamente.";
      cargarClientes();
    } catch (err) {
      msg.className = "msg err";
      msg.textContent = "Error de conexión con el servidor.";
    }
  });

  document.getElementById("formCliente").addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = document.getElementById("mensajeForm");

    const payload = {
      id_Usuario: null,
      id_Tipo_Cliente: Number(document.getElementById("id_Tipo_Cliente").value),
      id_Estado_Cliente: Number(document.getElementById("id_Estado_Cliente").value),
      rtn: document.getElementById("rtn").value,
      primer_Nombre: document.getElementById("primer_Nombre").value,
      segundo_Nombre: document.getElementById("segundo_Nombre").value || null,
      primer_Apellido: document.getElementById("primer_Apellido").value,
      segundo_Apellido: document.getElementById("segundo_Apellido").value || null,
      genero: document.getElementById("genero").value,
      telefono: document.getElementById("telefono").value,
      correo: document.getElementById("correo").value,
      es_Exonerado: document.getElementById("es_Exonerado").value === "true"
    };

    try {
      const res = await fetch(`${API_URL}/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (!res.ok) {
        msg.className = "msg err";
        msg.textContent = data.error || "Error al guardar cliente";
        return;
      }
      msg.className = "msg ok";
      msg.textContent = "Cliente registrado correctamente.";
      e.target.reset();
      cargarClientes();
    } catch (err) {
      msg.className = "msg err";
      msg.textContent = "Error de conexión con el servidor.";
    }
  });

  cargarClientes();
});
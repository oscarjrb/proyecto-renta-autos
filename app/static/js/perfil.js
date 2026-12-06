(function () {
  const URL_PERFIL = "/acceso/perfil";
  const modal = document.getElementById("modalPerfil");
  const campo = (id) => document.getElementById("pf_" + id);
  const esc = (texto) => String(texto ?? "")
    .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;").replaceAll("'", "&#39;");

  const PERSONALES = ["primer_Nombre", "segundo_Nombre", "primer_Apellido", "segundo_Apellido", "genero", "telefono", "correo"];
  let tipoPerfil = null;

  function mensaje(texto, tipo) {
    const caja = campo("mensaje");
    caja.className = "perfil-msg " + (tipo || "");
    caja.textContent = texto || "";
  }

  function llenarSelect(id, opciones) {
    campo(id).innerHTML = opciones.map((o) => `<option value="${o.id}">${esc(o.nombre)}</option>`).join("");
  }

  function mostrarTarjetas(tarjetas) {
    const caja = campo("tarjetas");
    if (!tarjetas.length) {
      caja.innerHTML = '<p class="perfil-nota">No tienes tarjetas registradas.</p>';
      return;
    }
    caja.innerHTML = tarjetas.map((t) => `
      <div class="perfil-tarjeta">
        <span>${esc(t.nombre_Marca_Tarjeta)} ${esc(t.nombre_Tipo_Tarjeta)} **** ${esc(t.ultimos_Digitos)}
          (${esc(t.nombre_Banco)})${t.es_Principal ? " <strong>Principal</strong>" : ""}</span>
        <button type="button" class="perfil-btn-borrar" data-borrar-tarjeta="${t.id_Tarjeta}">Eliminar</button>
      </div>
    `).join("");
  }

  function llenarFormulario(perfil) {
    const d = perfil.datos;
    tipoPerfil = perfil.tipo;
    PERSONALES.forEach((nombre) => (campo(nombre).value = d[nombre] || ""));
    ["password_actual", "password_nueva", "password_repetir", "numero_Tarjeta"].forEach((n) => (campo(n).value = ""));

    if (perfil.tipo === "cliente") {
      campo("info").innerHTML = `RTN: <strong>${esc(d.rtn)}</strong> · Tipo de cliente: <strong>${esc(d.tipo_cliente)}</strong>`;
      campo("seccionCliente").hidden = false;

      const cat = perfil.catalogos;
      llenarSelect("id_Banco", cat.bancos);
      llenarSelect("id_Marca_Tarjeta", cat.marcas);
      llenarSelect("id_Tipo_Tarjeta", cat.tipos_tarjeta);
      campo("es_Principal").checked = true;

      const marcadas = d.licencia ? d.licencia.categorias.map((c) => c.id) : [];
      campo("categorias").innerHTML = cat.categorias_licencia.map((c) => `
        <label><input type="checkbox" value="${c.id}" ${marcadas.includes(c.id) ? "checked" : ""}> ${esc(c.nombre)}</label>
      `).join("");
      campo("numero_Licencia").value = d.licencia ? d.licencia.numero_Licencia : "";
      campo("fecha_Vencimiento").value = d.licencia ? d.licencia.fecha_Vencimiento : "";
      mostrarTarjetas(d.tarjetas);
    } else {
      campo("info").innerHTML = `RTN: <strong>${esc(d.rtn)}</strong> · Puesto: <strong>${esc(d.puesto)}</strong>`
        + (d.sucursal ? ` · Sucursal: <strong>${esc(d.sucursal)}</strong>` : "");
      campo("seccionCliente").hidden = true;
    }
  }

  function leerFormulario() {
    const datos = {};
    PERSONALES.forEach((nombre) => (datos[nombre] = campo(nombre).value.trim()));
    if (!datos.primer_Nombre || !datos.primer_Apellido || !datos.telefono || !datos.correo) {
      throw new Error("Nombre, apellido, teléfono y correo son obligatorios.");
    }

    const nueva = campo("password_nueva").value;
    if (nueva) {
      if (nueva.length < 6) throw new Error("La contraseña nueva debe tener al menos 6 caracteres.");
      if (nueva !== campo("password_repetir").value) throw new Error("Las contraseñas nuevas no coinciden.");
      datos.password_actual = campo("password_actual").value;
      datos.password_nueva = nueva;
    }

    if (tipoPerfil === "cliente") {
      const numero = campo("numero_Licencia").value.trim();
      const fecha = campo("fecha_Vencimiento").value;
      const categorias = [...campo("categorias").querySelectorAll("input:checked")].map((c) => Number(c.value));
      if (numero || fecha || categorias.length) {
        if (!numero || !fecha || !categorias.length) {
          throw new Error("Para la licencia llena el número, la fecha de vencimiento y al menos una categoría.");
        }
        datos.licencia = { numero_Licencia: numero, fecha_Vencimiento: fecha, categorias };
      }

      const tarjeta = campo("numero_Tarjeta").value.replace(/\D/g, "");
      if (tarjeta) {
        if (tarjeta.length < 13 || tarjeta.length > 19) throw new Error("El número de tarjeta debe tener entre 13 y 19 dígitos.");
        datos.tarjeta = {
          numero_Tarjeta: tarjeta,
          id_Banco: Number(campo("id_Banco").value),
          id_Marca_Tarjeta: Number(campo("id_Marca_Tarjeta").value),
          id_Tipo_Tarjeta: Number(campo("id_Tipo_Tarjeta").value),
          es_Principal: campo("es_Principal").checked,
        };
      }
    }
    return datos;
  }

  async function abrir() {
    mensaje("Cargando...");
    modal.hidden = false;
    const res = await fetch(URL_PERFIL);
    const data = await res.json();
    if (!res.ok) {
      mensaje(data.error || "No se pudo cargar tu perfil.", "err");
      return;
    }
    llenarFormulario(data);
    mensaje("");
  }

  function cerrar() {
    modal.hidden = true;
  }

  async function guardar(e) {
    e.preventDefault();
    let datos;
    try {
      datos = leerFormulario();
    } catch (err) {
      mensaje(err.message, "err");
      return;
    }
    const res = await fetch(URL_PERFIL, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(datos),
    });
    const data = await res.json();
    if (!res.ok) {
      mensaje(data.error || "No se pudieron guardar los cambios.", "err");
      return;
    }
    llenarFormulario(data);
    mensaje("Datos guardados correctamente.", "ok");
    // Actualiza el nombre en el nav
    const nombre = `${data.datos.primer_Nombre} ${data.datos.primer_Apellido} · Mi perfil`;
    document.querySelectorAll("[data-abrir-perfil]").forEach((btn) => (btn.textContent = nombre));
  }

  async function borrarTarjeta(idTarjeta) {
    if (!confirm("¿Eliminar esta tarjeta?")) return;
    const res = await fetch(`${URL_PERFIL}/tarjetas/${idTarjeta}`, { method: "DELETE" });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      mensaje(data.error || "No se pudo eliminar la tarjeta.", "err");
      return;
    }
    await abrir();
    mensaje("Tarjeta eliminada.", "ok");
  }

  document.querySelectorAll("[data-abrir-perfil]").forEach((btn) => btn.addEventListener("click", abrir));
  modal.querySelectorAll("[data-cerrar-perfil]").forEach((btn) => btn.addEventListener("click", cerrar));
  modal.addEventListener("click", (e) => {
    if (e.target === modal) cerrar();
    const btn = e.target.closest("[data-borrar-tarjeta]");
    if (btn) borrarTarjeta(btn.dataset.borrarTarjeta);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !modal.hidden) cerrar();
  });
  document.getElementById("formPerfil").addEventListener("submit", guardar);
})();
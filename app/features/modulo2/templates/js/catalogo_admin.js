const API = "/fleet";
const $ = id => document.getElementById(id);

let vehiculos = [];
let mantenimientos = [];
let editando = false;

const peticion = async (url, method = "GET", datos = null) => {
    const response = await fetch(API + url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: datos ? JSON.stringify(datos) : undefined
    });

    const resultado = await response.json();

    if (!response.ok) {
        throw new Error(resultado.mensaje || resultado.detail || "Error en la petición");
    }

    return resultado;
};


async function cargarDatos() {
    try {
        const [resumen, flota, servicios] = await Promise.all([
            peticion("/admin/resumen"),
            peticion("/admin/vehiculos"),
            peticion("/admin/mantenimientos")
        ]);

        $("totalVehiculos").textContent = resumen.total_vehiculos;
        $("disponibles").textContent = resumen.disponibles;
        $("rentados").textContent = resumen.rentados;
        $("taller").textContent = resumen.taller;

        vehiculos = flota.vehiculos;
        mantenimientos = servicios.mantenimientos;

        llenarFiltros();
        renderVehiculos();
        renderMantenimientos();

    } catch (error) {
        alert(error.message);
    }
}

async function cargarOpciones() {
    const opciones = [
        ["version", "/admin/opciones/versiones"],
        ["sucursal", "/admin/opciones/sucursales"],
        ["estado", "/estados"]
    ];

    await Promise.all(opciones.map(async ([id, url]) => {
        const { opciones } = await peticion(url);

        $(id).innerHTML = `<option value="">Selecciona una opción</option>`;

        opciones.forEach(item => {
            $(id).add(new Option(item.nombre, item.id));
        });
    }));
}

function llenarFiltros() {
    const estados = [...new Set(vehiculos.map(v => v.disponibilidad))];

    $("filtroEstado").innerHTML = '<option value="">Todos los estados</option>';

    estados.forEach(estado => {
        $("filtroEstado").add(new Option(estado, estado));
    });

    $("vehiculoMantenimiento").innerHTML =
        '<option value="">Selecciona un vehículo</option>';

    vehiculos.forEach(v => {
        $("vehiculoMantenimiento").add(
            new Option(`${v.placa} - ${v.marca} ${v.modelo}`, v.id_vehiculo)
        );
    });
}

function renderVehiculos() {
    const texto = $("buscar").value.toLowerCase();
    const estado = $("filtroEstado").value;

    const filtrados = vehiculos.filter(v => {
        const coincide = [v.placa, v.vin, v.marca, v.modelo]
            .some(valor => String(valor).toLowerCase().includes(texto));

        return coincide && (!estado || v.disponibilidad === estado);
    });

    $("cantidadResultados").textContent = `${filtrados.length} vehículos`;

    $("tablaVehiculos").innerHTML = filtrados.length
        ? filtrados.map(v => `
            <tr class="border-t hover:bg-gray-50">
                <td class="p-3 font-semibold">${v.placa}</td>
                <td class="p-3">${v.marca} ${v.modelo}</td>
                <td class="p-3">${v.anio}</td>
                <td class="p-3">${Number(v.kilometraje_actual).toLocaleString()} km</td>
                <td class="p-3">${v.disponibilidad}</td>
                <td class="p-3 whitespace-nowrap">
                    <button data-editar="${v.id_vehiculo}" class="text-blue-600 mr-2 cursor-pointer">Editar</button>
                    <button data-eliminar="${v.id_vehiculo}" class="text-red-600 cursor-pointer">Eliminar</button>
                </td>
            </tr>
        `).join("")
        : `<tr><td colspan="6" class="p-5 text-center text-gray-500">Sin resultados</td></tr>`;
}

function renderMantenimientos() {
    $("listaMantenimientos").innerHTML = mantenimientos.length
        ? mantenimientos.map(m => `
            <article class="border rounded-lg p-3">
                <p class="font-semibold">${m.tipo_servicio} · ${m.placa}</p>
                <p class="text-sm text-gray-500">${m.marca} ${m.modelo}</p>
                <p class="text-sm text-gray-500">
                    ${String(m.fecha_programada).substring(0, 10)}
                    ${m.kilometraje_programado !== null ? ` · ${m.kilometraje_programado} km` : ""}
                </p>
                <p class="text-sm">${m.notas || ""}</p>
                <span class="text-sm text-orange-600">${m.estado_mantenimiento}</span>
            </article>
        `).join("")
        : `<p class="text-gray-500">No hay servicios programados.</p>`;
}

function abrirVehiculo(id = null) {
    editando = id !== null;
    $("formVehiculo").reset();
    $("errorVehiculo").textContent = "";

    const v = vehiculos.find(item => item.id_vehiculo === id);

    $("idVehiculo").value = id || "";
    $("tituloVehiculo").textContent = editando ? "Editar vehículo" : "Nuevo vehículo";

    if (v) {
        $("version").value = v.id_version;
        $("sucursal").value = v.id_sucursal_actual;
        $("estado").value = v.id_estado;

        $("placa").value = v.placa;
        $("vin").value = v.vin;
        $("motor").value = v.numero_motor;
        $("color").value = v.color;
        $("kilometraje").value = v.kilometraje_actual;
        $("combustibleActual").value = v.nivel_combustible_actual;
        $("tarifa").value = v.tarifa_personalizada ?? "";
    }

    $("modalVehiculo").showModal();
}

$("formVehiculo").addEventListener("submit", async e => {
    e.preventDefault();

    try {
        const datos = {
            id_version: Number($("version").value),
            id_sucursal_actual: Number($("sucursal").value),
            id_estado: Number($("estado").value),
            placa: $("placa").value.trim(),
            vin: $("vin").value.trim(),
            numero_motor: $("motor").value.trim(),
            color: $("color").value.trim(),
            kilometraje_actual: Number($("kilometraje").value),
            nivel_combustible_actual: Number($("combustibleActual").value),
            tarifa_personalizada: $("tarifa").value ? Number($("tarifa").value) : null
        };

        if (!datos.id_version || !datos.id_sucursal_actual || !datos.id_estado ||
            datos.vin.length !== 17 || datos.kilometraje_actual < 0 ||
            datos.nivel_combustible_actual < 0 || datos.nivel_combustible_actual > 100) {
            throw new Error("Revisa los campos obligatorios.");
        }

        const id = $("idVehiculo").value;

        await peticion(
            editando ? `/admin/vehiculos/${id}` : "/admin/vehiculos",
            editando ? "PUT" : "POST",
            datos
        );

        $("modalVehiculo").close();
        await cargarDatos();
        alert("Vehículo guardado correctamente.");

    } catch (error) {
        $("errorVehiculo").textContent = error.message;
    }
});

async function eliminarVehiculo(id) {
    if (!confirm("¿Deseas eliminar este vehículo?")) return;

    try {
        await peticion(`/admin/vehiculos/${id}`, "DELETE");
        await cargarDatos();
    } catch (error) {
        alert(error.message);
    }
}

$("formMantenimiento").addEventListener("submit", async e => {
    e.preventDefault();

    try {
        const datos = {
            id_vehiculo: Number($("vehiculoMantenimiento").value),
            tipo_servicio: $("tipoServicio").value.trim(),
            fecha_programada: $("fechaServicio").value,
            kilometraje_programado: $("kmServicio").value
                ? Number($("kmServicio").value) : null,
            notas: $("notasServicio").value.trim() || null
        };

        if (!datos.id_vehiculo || !datos.tipo_servicio || !datos.fecha_programada) {
            throw new Error("Completa los campos obligatorios.");
        }

        if (datos.kilometraje_programado !== null && datos.kilometraje_programado < 0) {
            throw new Error("El kilometraje no puede ser negativo.");
        }

        await peticion("/admin/mantenimientos", "POST", datos);

        $("modalMantenimiento").close();
        $("formMantenimiento").reset();

        await cargarDatos();
        alert("Mantenimiento programado correctamente.");

    } catch (error) {
        $("errorMantenimiento").textContent = error.message;
    }
});


$("buscar").addEventListener("input", renderVehiculos);
$("filtroEstado").addEventListener("change", renderVehiculos);

$("nuevoVehiculo").addEventListener("click", () => abrirVehiculo());
$("nuevoMantenimiento").addEventListener("click", () => {
    $("formMantenimiento").reset();
    $("errorMantenimiento").textContent = "";
    $("modalMantenimiento").showModal();
});

$("tablaVehiculos").addEventListener("click", e => {
    const editar = e.target.closest("[data-editar]");
    const eliminar = e.target.closest("[data-eliminar]");

    if (editar) abrirVehiculo(Number(editar.dataset.editar));
    if (eliminar) eliminarVehiculo(Number(eliminar.dataset.eliminar));
});

document.querySelectorAll(".cerrarModal").forEach(boton => {
    boton.addEventListener("click", () => {
        boton.closest("dialog").close();
    });
});

async function iniciar() {
    await cargarOpciones();
    await cargarDatos();
}

iniciar();

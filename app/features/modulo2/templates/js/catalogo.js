import { getData } from "./api.mjs";
import { createCard } from "./elements.mjs";

const btnBuscar = document.querySelector("#buscar_disponibilidad");
const cardContainer = document.querySelector("#card_container");

const anioDesde = document.querySelector("#desde");
const anioHasta = document.querySelector("#hasta");
const selectCategoria = document.querySelector("#categoria");
const selectTransmision = document.querySelector("#transmision");
const btnSiguientePagina = document.querySelector("#siguiente_pagina");
const spanTotalEncontrados = document.querySelector("#total_encontrados");

const RUTA_COTIZACIONES = "/cotizaciones/nueva";

async function llenarSelect(select, url, clave) {
    const data = await getData(url);
    const items = Array.isArray(data)
        ? data
        : (clave ? data[clave] : Object.values(data).find(Array.isArray));

    items.forEach(({ id, nombre }) => {
        const option = document.createElement("option");
        option.value = nombre;
        option.textContent = nombre;
        select.appendChild(option);
    });
}

await Promise.all([
    llenarSelect(selectCategoria, "/fleet/categorias"),
    llenarSelect(selectTransmision, "/fleet/transmisiones"),
]);

let offset = 0;
const limite = 12;

function construirParametros() {
    const params = new URLSearchParams();

    if (anioDesde.value) {
        params.append("desde", anioDesde.value);
    }

    if (anioHasta.value) {
        params.append("hasta", anioHasta.value);
    }

    if (selectCategoria.value !== "Todas") {
        params.append("categoria", selectCategoria.value);
    }

    if (selectTransmision.value !== "Todas") {
        params.append("transmision", selectTransmision.value);
    }

    params.append("limite", limite);
    params.append("paso", offset);

    return params.toString();
}

function construirUrlCotizacion(item) {
    const url = new URL(RUTA_COTIZACIONES, window.location.origin);
    if (item.id_vehiculo !== undefined && item.id_vehiculo !== null) {
        url.searchParams.set("id_vehiculo", item.id_vehiculo);
    }
    return `${url.pathname}${url.search}`;
}

async function buscarVehiculos() {
    cardContainer.innerHTML = "";

    const parametros = construirParametros();

    const data = await getData(
        `/fleet/?${parametros}`
    );

    data.vehiculos.forEach(item => {
        const urlCotizacion = construirUrlCotizacion(item);
        const cardVehicle = createCard(
            item.disponibilidad,
            item.marca,
            item.modelo,
            item.anio,
            item.categoria,
            item.placa,
            item.transmision,
            item.pasajeros,
            item.combustible,
            item.tarifa_diaria,
            urlCotizacion
        );

        cardContainer.appendChild(cardVehicle);
    });

    spanTotalEncontrados.textContent = `${data.total} vehiculos encontrados`;

    btnSiguientePagina.disabled = data.vehiculos.length < limite;
}

btnBuscar.addEventListener("click", (event) => {
    event.preventDefault();

    offset = 0;
    buscarVehiculos();
});

btnSiguientePagina.addEventListener("click", () => {
    offset += limite;
    buscarVehiculos();
});

buscarVehiculos();
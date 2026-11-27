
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


async function buscarVehiculos() {
    cardContainer.innerHTML = "";

    const parametros = construirParametros();

    const data = await getData(
        `http://localhost:5000/fleet/?${parametros}`
    );

    data.vehiculos.forEach(item => {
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
            "#"
        );

        cardContainer.appendChild(cardVehicle);
    });

    spanTotalEncontrados.textContent = `${data.total} vehiculos encontrados`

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

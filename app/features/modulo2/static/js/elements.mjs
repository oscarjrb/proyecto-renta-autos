function createCard(
    estado,
    marca,
    modelo,
    anio,
    tipoVehiculo,
    placa,
    transmision,
    pasajeros,
    tipoCombustible,
    precio,
    urlRentar,
    imagenUrl
) {
    const cardCar = document.createElement("article");
    cardCar.className = "overflow-hidden rounded-xl border border-gray-200 bg-white shadow-md w-";

    const photo = document.createElement("div");
    photo.className = "relative flex h-36 min-w-full items-center justify-center bg-gray-100 text-5xl overflow-hidden;";

    const imgAuto = document.createElement("img");
    imgAuto.className = "object-cover h-36 min-w-full"
    imgAuto.src = imagenUrl || "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR7iKVgg-LmgtMmzH1L1qQUGIaTFp_QYIlx-nIXCoBGoA&s=10";

    const statusSpan = document.createElement("span");
    statusSpan.textContent = estado;
    statusSpan.className = "absolute right-2 top-2 rounded-full bg-green-100 px-3 py-1 text-xs font-semibold text-green-700 z-10";
    if (estado !== "Disponible") statusSpan.classList.add("bg-orange-500", "text-white");

    const body = document.createElement("div");
    body.className = "p-4";

    const titulo = document.createElement("h3");
    titulo.textContent = `${marca} ${modelo} • ${anio}`;
    titulo.className = "text-xl font-bold text-gray-800";

    const cat = document.createElement("p");
    cat.textContent = `${tipoVehiculo} · Placa ${placa}`;
    cat.className = "mt-2 text-sm text-gray-500";

    const specs = document.createElement("p");
    specs.textContent = `${transmision} · ${pasajeros} pasajeros · ${tipoCombustible}`;
    specs.className = "mt-2 text-sm text-gray-600";

    const footer = document.createElement("div");
    footer.className = "flex items-center justify-between border-t border-gray-200 bg-gray-50 p-4";

    const tarifa = document.createElement("span");
    tarifa.textContent = `L ${precio} / día`;
    tarifa.className = "font-bold text-blue-600";

    const rentar = document.createElement("a");
    rentar.textContent = "Cotizar";
    rentar.className = "rounded-lg bg-blue-500 px-4 py-2 text-sm font-semibold text-white transition hover:bg-blue-600";
    rentar.href = estado === "Disponible" ? urlRentar : "#";

    rentar.addEventListener("click", (e) => {
        if (estado !== "Disponible") {
            e.preventDefault();
            alert("Este elemento no está disponible para cotizar.");
        }
    });

    photo.appendChild(imgAuto);
    photo.appendChild(statusSpan);

    body.appendChild(titulo);
    body.appendChild(cat);
    body.appendChild(specs);

    footer.appendChild(tarifa);
    footer.appendChild(rentar);

    cardCar.appendChild(photo);
    cardCar.appendChild(body);
    cardCar.appendChild(footer);

    return cardCar;
}

export {
    createCard
};
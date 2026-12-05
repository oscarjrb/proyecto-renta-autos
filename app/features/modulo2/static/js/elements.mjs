// Evita que un texto de la BD se interprete como HTML
const esc = (texto) => String(texto ?? "")
  .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;").replaceAll("'", "&#39;");

function createCard(
  estado, marca, modelo, anio, tipoVehiculo,
  placa, transmision, pasajeros, tipoCombustible, precio, urlRentar
) {
  const card = document.createElement("article");
  card.className = "overflow-hidden rounded-xl border border-gray-200 bg-white shadow-md";

  const disponible = estado === "Disponible";
  const badgeClass = disponible
    ? "bg-green-100 text-green-700"
    : "bg-orange-500 text-white";

  card.innerHTML = `
    <div class="relative flex h-36 items-center justify-center bg-gray-100 text-5xl">
      <img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR7iKVgg-LmgtMmzH1L1qQUGIaTFp_QYIlx-nIXCoBGoA&s=10" alt="${marca} ${modelo}">
      <span class="absolute right-2 top-2 rounded-full px-3 py-1 text-xs font-semibold z-10 ${badgeClass}">${esc(estado)}</span>
    </div>
    <div class="p-4">
      <h3 class="text-xl font-bold text-gray-800">${esc(marca)} ${esc(modelo)} • ${esc(anio)}</h3>
      <p class="mt-2 text-sm text-gray-500">${esc(tipoVehiculo)} | Placa ${esc(placa)}</p>
      <p class="mt-2 text-sm text-gray-600">${esc(transmision)} | ${esc(pasajeros)} pasajeros | ${esc(tipoCombustible)}</p>
    </div>
    <div class="flex items-center justify-between border-t border-gray-200 bg-gray-50 p-4">
      <span class="font-bold text-blue-600">L ${esc(precio)} / día</span>
      <a href="${disponible ? esc(urlRentar) : "#"}" data-cotizar class="rounded-lg bg-blue-500 px-4 py-2 text-sm font-semibold text-white transition hover:bg-blue-600">Cotizar</a>
    </div>
  `;

  card.querySelector("[data-cotizar]").addEventListener("click", (e) => {
    if (!disponible) {
      e.preventDefault();
      alert("Este elemento no está disponible para cotizar.");
    }
  });

  return card;
}

export { createCard };
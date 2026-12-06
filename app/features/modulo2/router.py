"""Endpoints de gestion de Flota"""

from flask import Blueprint, request, render_template, session, redirect, url_for
from spectree import Response
from app.core.docs import spec
from app.core.sesion import ADMINS, OFICINA, requiere_rol
from app.features.modulo2.schemas import (
    ActualizarVehiculo,
    AdminResumen,
    AgregarVehiculo,
    CardResponse,
    FlotaQuery,
    FlotaResponse,
    VehiculosResponses,
    CatalogoSelectResponse,
    OpcionSelect,
    AdminVehiculosResponse,
    AdminVehiculoResponse,
)
from app.features.modulo2.service import (
    datos_generales,
    delete_vehiculo,
    insertar_vehiculo,
    poner_en_mantenimiento,
    seleccionar_vehiculos,
    update_vehiculo,
    vehiculo_seleccionado,
    obtener_categorias,
    obtener_transmisiones,
    obtener_estados_vehiculo,
    obtener_vehiculos_admin,
    obtener_versiones,
    obtener_sucursales,
)

fleet_bp = Blueprint(
    "fleet",
    __name__,
    url_prefix="/fleet",
    template_folder="templates",
    static_folder="static",
    static_url_path="/static"
)

@fleet_bp.before_request
def revisar_permisos():
    """El catalogo es publico (menos para el inspector). Bajo /fleet/admin el personal de oficina
    (admin, gerente, asesor) solo puede consultar; modificar es solo para admin y gerente"""
    rol = session.get("rol")
    if rol == "inspector" and request.path == "/fleet/catalogo":
        return redirect(url_for("insp_bp.vista"))
    if request.path.startswith("/fleet/admin"):
        es_api = request.path != "/fleet/admin"
        roles = OFICINA if request.method == "GET" else ADMINS
        return requiere_rol(roles, json=es_api)
    return None

@fleet_bp.get("/catalogo")
def vista_catalogo():
    """Pagina de catalogo"""
    return render_template("catalogo.html")

@fleet_bp.get("/")
@spec.validate(query=FlotaQuery ,tags=["Flota"], resp=Response(HTTP_200=FlotaResponse))
def catalogo():
    """Trae todo el catalogo de vehiculos tomando en cuenta los parametros"""
    q = request.context.query
    resp = seleccionar_vehiculos(q.desde, q.hasta, q.categoria, q.transmision, q.limite, q.paso)
    return FlotaResponse(
                vehiculos=[CardResponse(**v) for v in resp],
                total=len(resp)
            ).model_dump(mode="json")

@fleet_bp.get("/<int:id_vehiculo>")
@spec.validate(tags=["Flota"], resp=Response(
    HTTP_200=CardResponse,
    HTTP_400=VehiculosResponses,
    HTTP_409=VehiculosResponses,
    HTTP_500=VehiculosResponses
    ))
def vehiculo(id_vehiculo):
    """Trae la info de un vehiculo para mostrarla en un modal"""
    resp = vehiculo_seleccionado(id_vehiculo)
    if resp is None:
        return VehiculosResponses(
            codigo=404,
            mensaje="Vehículo no encontrado"
        ).model_dump(mode="json"), 404

    if "codigo" in resp:
        return VehiculosResponses(**resp).model_dump(mode="json"), 500

    return CardResponse(**resp).model_dump(mode="json")

#CRUD

@fleet_bp.get("/admin/resumen")
@spec.validate(tags=["Flota"], resp=Response(HTTP_200=AdminResumen))
def datos_generales_admin():
    """Devuelve datos generales sobre la flota de vehiculos"""
    datos = datos_generales()
    return AdminResumen(**datos).model_dump(mode="json")

@fleet_bp.post("/admin/vehiculos")
@spec.validate(json=AgregarVehiculo, tags=["Flota"], resp=Response(
    HTTP_200=VehiculosResponses,
    HTTP_400=VehiculosResponses,
    HTTP_409=VehiculosResponses,
    HTTP_500=VehiculosResponses
    ))
def agregar_vehiculo():
    """Agregar un vehiculo a la base de datos"""
    datos = request.context.json
    respuesta = insertar_vehiculo(datos)
    return VehiculosResponses(**respuesta).model_dump(mode="json")

@fleet_bp.put("/admin/vehiculos/<int:id_vehiculo>")
@spec.validate(json=ActualizarVehiculo, tags=["Flota"], resp=Response(
    HTTP_200=VehiculosResponses,
    HTTP_400=VehiculosResponses,
    HTTP_409=VehiculosResponses,
    HTTP_500=VehiculosResponses
    ))
def actualizar_vehiculo(id_vehiculo):
    """Actualizar datos de un vehiculo"""
    datos = request.context.json
    respuesta = update_vehiculo(id_vehiculo, datos)
    return VehiculosResponses(**respuesta).model_dump(mode="json")

@fleet_bp.delete("/admin/vehiculos/<int:id_vehiculo>")
@spec.validate(tags=["Flota"], resp=Response(
    HTTP_204=VehiculosResponses,
    HTTP_400=VehiculosResponses,
    HTTP_409=VehiculosResponses,
    HTTP_500=VehiculosResponses
    ))
def eliminar_vehiculo(id_vehiculo):
    """Eliminar un vehiculo"""
    respuesta = delete_vehiculo(id_vehiculo)
    return VehiculosResponses(**respuesta).model_dump(mode="json")

# CATALOGOS PARA SELECTS

@fleet_bp.get("/categorias")
@spec.validate(
    tags=["Flota"],
    resp=Response(HTTP_200=CatalogoSelectResponse)
)
def listar_categorias():
    """Obtener todas las categorias"""
    datos = obtener_categorias()

    return CatalogoSelectResponse(
        opciones=[OpcionSelect(**item) for item in datos]
    ).model_dump(mode="json")


@fleet_bp.get("/transmisiones")
@spec.validate(
    tags=["Flota"],
    resp=Response(HTTP_200=CatalogoSelectResponse)
)
def listar_transmisiones():
    """Obtener todos los tipos de transmision"""
    datos = obtener_transmisiones()

    return CatalogoSelectResponse(
        opciones=[OpcionSelect(**item) for item in datos]
    ).model_dump(mode="json")


@fleet_bp.get("/estados")
@spec.validate(
    tags=["Flota"],
    resp=Response(HTTP_200=CatalogoSelectResponse)
)
def listar_estados_vehiculo():
    """Obtener todos los estados"""
    datos = obtener_estados_vehiculo()

    return CatalogoSelectResponse(
        opciones=[OpcionSelect(**item) for item in datos]
    ).model_dump(mode="json")



# PAGINA DE ADMINISTRACION

@fleet_bp.get("/admin")
def pagina_admin():
    """pagina web para admin flota"""
    return render_template("catalogo_admin.html", puede_modificar=session.get("rol") in ADMINS)


# VEHICULOS ADMINISTRATIVOS

@fleet_bp.get("/admin/vehiculos")
@spec.validate(
    tags=["Flota"],
    resp=Response(HTTP_200=AdminVehiculosResponse)
)
def listar_vehiculos_admin():
    """Devuelve la lista de vehiculos para la pagina del admin"""
    datos = obtener_vehiculos_admin()

    return AdminVehiculosResponse(
        vehiculos=[
            AdminVehiculoResponse(**item)
            for item in datos
        ],
        total=len(datos)
    ).model_dump(mode="json")


# OPCIONES DE FORMULARIOS

@fleet_bp.get("/admin/opciones/versiones")
@spec.validate(
    tags=["Flota"],
    resp=Response(HTTP_200=CatalogoSelectResponse)
)
def listar_versiones():
    """retorna las versiones de vehiculos disponibles"""
    datos = obtener_versiones()

    return CatalogoSelectResponse(
        opciones=[OpcionSelect(**item) for item in datos]
    ).model_dump(mode="json")


@fleet_bp.get("/admin/opciones/sucursales")
@spec.validate(
    tags=["Flota"],
    resp=Response(HTTP_200=CatalogoSelectResponse)
)
def listar_sucursales():
    """retorna la lista de suscursales"""
    datos = obtener_sucursales()

    return CatalogoSelectResponse(
        opciones=[OpcionSelect(**item) for item in datos]
    ).model_dump(mode="json")

@fleet_bp.patch("/admin/vehiculos/<int:id_vehiculo>/mantenimiento")
@spec.validate(tags=["Flota"], resp=Response(HTTP_200=VehiculosResponses))
def agendar_mantenimiento(id_vehiculo):
    """Poner un vehiculo en mantenimiento"""
    respuesta = poner_en_mantenimiento(id_vehiculo)
    return VehiculosResponses(**respuesta).model_dump(mode="json")
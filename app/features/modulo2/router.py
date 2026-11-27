"""Endpoints de gestion de Flota"""

from flask import Blueprint, request
from spectree import Response
from app.core.docs import spec
from app.features.modulo2.schemas import (
    ActualizarVehiculo,
    AdminResumen,
    AgregarVehiculo,
    CardResponse,
    FlotaQuery,
    FlotaResponse,
    VehiculosResponses
)
from app.features.modulo2.service import (
    datos_generales,
    delete_vehiculo,
    insertar_vehiculo,
    seleccionar_vehiculos,
    update_vehiculo,
    vehiculo_seleccionado
)

fleet_bp = Blueprint("fleet", __name__, url_prefix="/fleet")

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

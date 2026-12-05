from flask import Blueprint, render_template, request
from spectree import Response
from app.core.docs import spec
from app.core.sesion import ADMINS, requiere_rol
from . import service
from .schemas import (
    ActualizarVehiculo,
    AdminResumen,
    AdminVehiculosResponse,
    AgregarVehiculo,
    CatalogoSelectResponse,
    FlotaQuery,
    FlotaResponse,
)

fleet_bp = Blueprint("fleet", __name__, url_prefix="/fleet", template_folder="templates", static_folder="static")


@fleet_bp.before_request
def revisar_permisos():
    # El catalogo es publico
    # Todo lo que esta debajo de /fleet/admin es solo para admin y gerente
    if request.path.startswith("/fleet/admin"):
        es_api = request.path != "/fleet/admin"
        return requiere_rol(ADMINS, json=es_api)
    return None


def _responder(resultado):
    return resultado, resultado["codigo"]


# ---------- Catálogo publico ----------

@fleet_bp.get("/catalogo")
def vista_catalogo():
    return render_template("catalogo.html")


@fleet_bp.get("/")
@spec.validate(query=FlotaQuery, resp=Response(HTTP_200=FlotaResponse), tags=["Flota"])
def catalogo():
    q = request.context.query
    vehiculos = service.seleccionar_vehiculos(q.desde, q.hasta, q.categoria, q.transmision, q.limite, q.paso)
    return {"vehiculos": vehiculos, "total": len(vehiculos)}


@fleet_bp.get("/categorias")
@spec.validate(resp=Response(HTTP_200=CatalogoSelectResponse), tags=["Flota"])
def listar_categorias():
    return {"opciones": service.obtener_categorias()}


@fleet_bp.get("/transmisiones")
@spec.validate(resp=Response(HTTP_200=CatalogoSelectResponse), tags=["Flota"])
def listar_transmisiones():
    return {"opciones": service.obtener_transmisiones()}


@fleet_bp.get("/estados")
@spec.validate(resp=Response(HTTP_200=CatalogoSelectResponse), tags=["Flota"])
def listar_estados_vehiculo():
    return {"opciones": service.obtener_estados_vehiculo()}


# ---------- Administracion ----------

@fleet_bp.get("/admin")
def pagina_admin():
    return render_template("catalogo_admin.html")


@fleet_bp.get("/admin/resumen")
@spec.validate(resp=Response(HTTP_200=AdminResumen), tags=["Flota"])
def datos_generales_admin():
    return service.datos_generales()


@fleet_bp.get("/admin/vehiculos")
@spec.validate(resp=Response(HTTP_200=AdminVehiculosResponse), tags=["Flota"])
def listar_vehiculos_admin():
    vehiculos = service.obtener_vehiculos_admin()
    return {"vehiculos": vehiculos, "total": len(vehiculos)}


@fleet_bp.get("/admin/opciones/versiones")
@spec.validate(resp=Response(HTTP_200=CatalogoSelectResponse), tags=["Flota"])
def listar_versiones():
    return {"opciones": service.obtener_versiones()}


@fleet_bp.get("/admin/opciones/sucursales")
@spec.validate(resp=Response(HTTP_200=CatalogoSelectResponse), tags=["Flota"])
def listar_sucursales():
    return {"opciones": service.obtener_sucursales()}


@fleet_bp.post("/admin/vehiculos")
@spec.validate(json=AgregarVehiculo, tags=["Flota"])
def agregar_vehiculo():
    return _responder(service.insertar_vehiculo(request.context.json))


@fleet_bp.put("/admin/vehiculos/<int:id_vehiculo>")
@spec.validate(json=ActualizarVehiculo, tags=["Flota"])
def actualizar_vehiculo(id_vehiculo):
    return _responder(service.update_vehiculo(id_vehiculo, request.context.json))


@fleet_bp.delete("/admin/vehiculos/<int:id_vehiculo>")
@spec.validate(tags=["Flota"])
def eliminar_vehiculo(id_vehiculo):
    return _responder(service.delete_vehiculo(id_vehiculo))


@fleet_bp.patch("/admin/vehiculos/<int:id_vehiculo>/mantenimiento")
@spec.validate(tags=["Flota"])
def agendar_mantenimiento(id_vehiculo):
    return _responder(service.poner_en_mantenimiento(id_vehiculo))
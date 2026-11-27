"""Endpoints de gestion de Flota"""

from flask import Blueprint, request
from spectree import Response
from app.core.docs import spec
from app.features.modulo2.schemas import CardResponse, FlotaQuery, FlotaResponse
from app.features.modulo2.service import seleccionar_vehiculos

fleet_bp = Blueprint("fleet", __name__, url_prefix="/fleet")

@fleet_bp.get("/")
@spec.validate(query=FlotaQuery ,tags=["Flota"], resp=Response(HTTP_200=FlotaResponse))
def catalogo():
    """Trae todo el catalogo de vehiculos tomando en cuenta los parametros"""
    q = request.context.query
    resp = seleccionar_vehiculos(q.desde, q.hasta, q.categoria, q.transmision, q.limite)
    return FlotaResponse(
                vehiculos=[CardResponse(**v) for v in resp],
                total=len(resp)
            ).model_dump(mode="json")

@fleet_bp.get("/vehiculo")
@spec.validate(query=FlotaQuery ,tags=["Flota"], resp=Response(HTTP_200=CardResponse))
def vehiculo():
    """Trae la info de un vehiculo para mostrarla en un modal"""
    return {"message": "Flota de vehiculos"}

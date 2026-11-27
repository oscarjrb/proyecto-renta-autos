"""Endpoints de gestion de Inspecciones"""

from flask import Blueprint
# from spectree import Response
from app.core.docs import spec

insp_bp = Blueprint("inspections", __name__, url_prefix="/inspections")

@insp_bp.get("/")
@spec.validate(tags=["Inspecciones"])
def ejemplo():
    pass
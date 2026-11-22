"""Endpoints de gestion de Facturacion"""

from flask import Blueprint
# from spectree import Response
from app.core.docs import spec

bill_bp = Blueprint("billing", __name__, url_prefix="/billing")

@bill_bp.get("/")
@spec.validate(tags=["Facturacion"])
def ejemplo():
    pass
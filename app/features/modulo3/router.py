"""Endpoints de gestion de Clientes"""

from flask import Blueprint
# from spectree import Response
from app.core.docs import spec

cust_bp = Blueprint("costumers", __name__, url_prefix="/costumers")

@cust_bp.get("/")
@spec.validate(tags=["Clientes"])
def ejemplo():
    pass
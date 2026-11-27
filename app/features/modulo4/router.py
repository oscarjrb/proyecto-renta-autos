"""Endpoints de gestion de Rentas"""

from flask import Blueprint
# from spectree import Response
from app.core.docs import spec

rent_bp = Blueprint("rentals", __name__, url_prefix="/rentals")

@rent_bp.get("/")
@spec.validate(tags=["Rentas"])
def ejemplo():
    pass
"""Endpoints de gestion de Reportes"""

from flask import Blueprint
# from spectree import Response
from app.core.docs import spec

rpt_bp = Blueprint("reports", __name__, url_prefix="/reports")

@rpt_bp.get("/")
@spec.validate(tags=["Reportes"])
def ejemplo():
    pass
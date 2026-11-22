"""Endpoints de Autenticación"""

from flask import Blueprint
# from spectree import Response
from app.core.docs import spec

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.get("/")
@spec.validate(tags=["Autenticación"])
def ejemplo():
    pass

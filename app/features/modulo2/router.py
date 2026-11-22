"""Endpoints de gestion de Flota"""

from flask import Blueprint
# from spectree import Response
from app.core.docs import spec

fleet_bp = Blueprint("fleet", __name__, url_prefix="/fleet")

@fleet_bp.get("/")
@spec.validate(tags=["Flota"])
def ejemplo():
    pass



# from spectree import Response
# from app.core.docs import spec

# bp = Blueprint("users", __name__, url_prefix="/users")

# @bp.get("/")
# def list_users():
#     pass


# @bp.post("/api")
# @spec.validate(json=UserCreate, resp=Response(HTTP_201=UserResponse), tags=["Usuarios"])
# def create_user():
#     data = request.context.json
#     ...
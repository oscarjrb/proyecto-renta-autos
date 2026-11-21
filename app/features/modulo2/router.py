# from flask import Blueprint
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
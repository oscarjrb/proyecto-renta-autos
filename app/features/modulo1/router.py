from flask import Blueprint, jsonify, render_template, request, session
from pydantic import ValidationError
from app.core.permisos import obtener_config_rol, obtener_rol_actual
from app.features.modulo1.schemas import ClienteRegistroRequest, LoginRequest
from app.features.modulo1.service import autenticar_usuario, registrar_cliente_y_usuario

auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/acceso",
    template_folder="templates",
)


@auth_bp.get("/login")
def vista_login():
    return render_template("login.html")


@auth_bp.get("/registro")
def vista_registro():
    return render_template("registro.html")


@auth_bp.get("/sesion")
def obtener_sesion():
    rol = obtener_rol_actual()
    config = obtener_config_rol(rol)
    return (
        jsonify(
            {
                "autenticado": rol is not None,
                "usuario_id": session.get("usuario_id"),
                "cliente_id": session.get("cliente_id"),
                "rol": rol or "invitado",
                "destino": config["destino_login"],
                "menu": config["menu"],
                "modulos": sorted(config["modulos"]),
            }
        ),
        200,
    )


@auth_bp.post("/login")
def post_login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Se requiere un cuerpo JSON válido"}), 400

    try:
        creds = LoginRequest(**data)
        resultado = autenticar_usuario(creds.identificador, creds.password)
        session.clear()
        session["usuario_id"] = resultado["id_Usuario"]
        session["rol"] = resultado["rol"]
        if resultado.get("cliente"):
            session["cliente_id"] = resultado["cliente"].get("id_Cliente")
        return jsonify(resultado), 200
    except ValidationError as exc:
        return jsonify({"error": "Error de validación", "detalles": exc.errors()}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 401
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@auth_bp.post("/registro")
def post_registro():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Se requiere un cuerpo JSON válido"}), 400

    try:
        datos_validados = ClienteRegistroRequest(**data)
        nuevo = registrar_cliente_y_usuario(datos_validados)
        session.clear()
        session["usuario_id"] = nuevo["id_Usuario"]
        session["rol"] = nuevo["rol"]
        session["cliente_id"] = nuevo["id_Cliente"]
        return jsonify(nuevo), 201
    except ValidationError as exc:
        return jsonify({"error": "Error de validación", "detalles": exc.errors()}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 409
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@auth_bp.post("/logout")
def post_logout():
    session.clear()
    return jsonify({"mensaje": "Sesión cerrada", "destino": "/acceso/login"}), 200
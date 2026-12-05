from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for
from pydantic import ValidationError
from .schemas import ClienteRegistroRequest, LoginRequest
from .service import autenticar_usuario, registrar_cliente_y_usuario

auth_bp = Blueprint("auth", __name__, url_prefix="/acceso", template_folder="templates", static_folder="static")

# Pagina principal despues de entrar
DESTINOS = {"admin": "/fleet/admin", "gerente": "/fleet/admin", "inspector": "/inspecciones/vista"}


def _destino(rol, next_url):
    # Si venia de otra página se regresa ahí, solo si es una ruta interna del sistema
    if next_url and next_url.startswith("/") and not next_url.startswith("//"):
        return next_url
    return DESTINOS.get(rol, "/fleet/catalogo")


def _iniciar_sesion(usuario):
    session.clear()
    session["usuario_id"] = usuario["id_Usuario"]
    session["rol"] = usuario["rol"]
    session["cliente_id"] = usuario["id_Cliente"]
    session["nombre_usuario"] = usuario["nombre"]


def _mensaje_validacion(exc):
    return "; ".join(err["msg"] for err in exc.errors())


@auth_bp.get("/login")
def vista_login():
    return render_template("login.html")


@auth_bp.get("/registro")
def vista_registro():
    return render_template("registro.html")


@auth_bp.post("/login")
def post_login():
    data = request.get_json(silent=True) or {}
    try:
        creds = LoginRequest(**data)
        usuario = autenticar_usuario(creds.identificador, creds.password)
    except ValidationError as exc:
        return jsonify({"error": _mensaje_validacion(exc)}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 401

    _iniciar_sesion(usuario)
    return jsonify({"rol": usuario["rol"], "destino": _destino(usuario["rol"], data.get("next"))}), 200


@auth_bp.post("/registro")
def post_registro():
    data = request.get_json(silent=True) or {}
    try:
        datos = ClienteRegistroRequest(**data)
        usuario = registrar_cliente_y_usuario(datos)
    except ValidationError as exc:
        return jsonify({"error": _mensaje_validacion(exc)}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 409

    _iniciar_sesion(usuario)
    return jsonify({"rol": "cliente", "destino": _destino("cliente", data.get("next"))}), 201


@auth_bp.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.vista_login"))
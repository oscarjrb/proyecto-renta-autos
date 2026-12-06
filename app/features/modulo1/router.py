import pymysql
from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for
from pydantic import ValidationError
from app.core.sesion import requiere_rol
from app.features.modulo3.service import eliminar_tarjeta
from .schemas import ClienteRegistroRequest, LoginRequest, PerfilUpdate
from .service import actualizar_perfil, autenticar_usuario, obtener_perfil, registrar_cliente_y_usuario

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


# ---------- Mi perfil ----------

def _error_bd(exc):
    if exc.args[0] == 1062 and "numero_Licencia" in exc.args[1]:
        return jsonify({"error": "Ese número de licencia ya está registrado a otra persona."}), 409
    if exc.args[0] == 1062:
        return jsonify({"error": "Ese correo ya está en uso por otra cuenta."}), 409
    if exc.args[0] == 1452:
        return jsonify({"error": "El banco, marca, tipo o categoría seleccionado no existe."}), 400
    return jsonify({"error": f"Error de base de datos: {exc.args[1]}"}), 500


@auth_bp.get("/perfil")
def get_perfil():
    resp = requiere_rol(json=True)
    if resp:
        return resp
    perfil = obtener_perfil(session["usuario_id"], session["rol"])
    if perfil is None:
        return jsonify({"error": "Tu usuario no tiene datos personales registrados."}), 404
    return jsonify(perfil)


@auth_bp.put("/perfil")
def put_perfil():
    resp = requiere_rol(json=True)
    if resp:
        return resp
    try:
        datos = PerfilUpdate(**(request.get_json(silent=True) or {}))
        session["nombre_usuario"] = actualizar_perfil(session["usuario_id"], session["rol"], datos)
    except ValidationError as exc:
        return jsonify({"error": _mensaje_validacion(exc)}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except pymysql.MySQLError as exc:
        return _error_bd(exc)
    return jsonify(obtener_perfil(session["usuario_id"], session["rol"]))


@auth_bp.delete("/perfil/tarjetas/<int:id_tarjeta>")
def delete_tarjeta_perfil(id_tarjeta):
    resp = requiere_rol(("cliente",), json=True)
    if resp:
        return resp
    try:
        if not eliminar_tarjeta(session["cliente_id"], id_tarjeta):
            return jsonify({"error": "Tarjeta no encontrada"}), 404
    except pymysql.MySQLError as exc:
        return _error_bd(exc)
    return jsonify({"mensaje": "Tarjeta eliminada"})
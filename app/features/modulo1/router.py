from urllib.parse import urlparse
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


def _es_ruta_segura(ruta: str | None) -> bool:
    if not ruta:
        return False
    parsed = urlparse(ruta)
    return not parsed.scheme and not parsed.netloc and ruta.startswith("/") and not ruta.startswith("//")


def _destino_por_rol(rol: str | None, next_url: str | None = None) -> str:
    if _es_ruta_segura(next_url):
        return next_url
    rol_limpio = str(rol or "").strip().lower()
    if rol_limpio in {"admin", "administrador", "gerente"}:
        return "/fleet/admin"
    if rol_limpio == "inspector":
        return "/inspecciones/vista"
    if rol_limpio in {"cliente", "asesor"}:
        return "/fleet/catalogo"
    config = obtener_config_rol(rol)
    destino = config.get("destino_login")
    if destino and destino not in {"/fleet", "/fleet/", "/inspections", "/inspections/"}:
        return destino
    return "/fleet/catalogo"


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
                "destino": _destino_por_rol(rol),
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

    next_url = request.args.get("next") or data.get("next")

    try:
        creds = LoginRequest(**data)
        resultado = autenticar_usuario(creds.identificador, creds.password)
        session.clear()
        session["usuario_id"] = resultado["id_Usuario"]
        session["rol"] = resultado["rol"]
        if resultado.get("cliente"):
            session["cliente_id"] = resultado["cliente"].get("id_Cliente")

        respuesta = dict(resultado)
        respuesta["destino"] = _destino_por_rol(resultado.get("rol"), next_url)
        return jsonify(respuesta), 200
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

    next_url = request.args.get("next") or data.get("next")

    try:
        datos_validados = ClienteRegistroRequest(**data)
        nuevo = registrar_cliente_y_usuario(datos_validados)
        session.clear()
        session["usuario_id"] = nuevo["id_Usuario"]
        session["rol"] = nuevo["rol"]
        session["cliente_id"] = nuevo["id_Cliente"]

        respuesta = dict(nuevo)
        respuesta["destino"] = _destino_por_rol(nuevo.get("rol"), next_url)
        return jsonify(respuesta), 201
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
from functools import wraps
from flask import jsonify, redirect, request, session


PERMISOS_POR_ROL = {
    "cliente": {
        "destino_login": "/fleet/catalogo",
        "menu": [
            {"label": "Catálogo", "url": "/fleet/catalogo"},
            {"label": "Cotizaciones", "url": "/cotizaciones/"},
        ],
        "modulos": {"catalogo", "cotizaciones"},
    },
    "asesor": {
        "destino_login": "/fleet/catalogo",
        "menu": [
            {"label": "Catálogo Asesor", "url": "/fleet/catalogo"},
            {"label": "Clientes", "url": "/costumers/vista"},
            {"label": "Cotizaciones", "url": "/cotizaciones/"},
        ],
        "modulos": {"catalogo", "clientes", "cotizaciones"},
    },
    "inspector": {
        "destino_login": "/inspecciones/vista",
        "menu": [
            {"label": "Inspecciones", "url": "/inspecciones/vista"},
        ],
        "modulos": {"inspecciones"},
    },
    "admin": {
        "destino_login": "/fleet/admin",
        "menu": [
            {"label": "Catálogo Admin", "url": "/fleet/admin"},
            {"label": "Catálogo", "url": "/fleet/catalogo"},
            {"label": "Clientes", "url": "/costumers/vista"},
            {"label": "Cotizaciones", "url": "/cotizaciones/"},
            {"label": "Inspecciones", "url": "/inspecciones/vista"},
            {"label": "Reportes", "url": "/reportes/"},
        ],
        "modulos": {
            "catalogo",
            "flota",
            "clientes",
            "cotizaciones",
            "inspecciones",
            "reportes",
        },
    },
    "gerente": {
        "destino_login": "/fleet/admin",
        "menu": [
            {"label": "Catálogo Admin", "url": "/fleet/admin"},
            {"label": "Catálogo", "url": "/fleet/catalogo"},
            {"label": "Clientes", "url": "/costumers/vista"},
            {"label": "Cotizaciones", "url": "/cotizaciones/"},
            {"label": "Inspecciones", "url": "/inspecciones/vista"},
            {"label": "Reportes", "url": "/reportes/"},
        ],
        "modulos": {
            "catalogo",
            "flota",
            "clientes",
            "cotizaciones",
            "inspecciones",
            "reportes",
        },
    },
}


def obtener_rol_actual() -> str | None:
    rol = session.get("rol")
    if not rol:
        return None
    return str(rol).strip().lower()


def obtener_config_rol(rol: str | None) -> dict:
    if not rol:
        return {
            "destino_login": "/fleet/catalogo",
            "menu": [
                {"label": "Catálogo", "url": "/fleet/catalogo"},
                {"label": "Iniciar Sesión", "url": "/acceso/login"},
                {"label": "Registrarse", "url": "/acceso/registro"},
            ],
            "modulos": {"catalogo"},
        }
    return PERMISOS_POR_ROL.get(rol, PERMISOS_POR_ROL["cliente"])


def requerir_roles(*roles_permitidos: str):
    roles_set = {r.strip().lower() for r in roles_permitidos}

    def decorador(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            rol = obtener_rol_actual()
            if not rol:
                if request.is_json or request.path.startswith("/api"):
                    return jsonify({"error": "Debe iniciar sesión"}), 401
                return redirect("/acceso/login")

            if rol not in roles_set:
                if request.is_json or request.path.startswith("/api"):
                    return jsonify({"error": "No tiene permisos para este recurso"}), 403
                config = obtener_config_rol(rol)
                return redirect(config["destino_login"])

            return func(*args, **kwargs)

        return wrapper

    return decorador
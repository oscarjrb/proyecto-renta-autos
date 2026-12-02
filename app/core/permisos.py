from flask import session

ROLES_CONFIG = {
    "cliente": {
        "destino_login": "/fleet/catalogo",
        "modulos": {"modulo1", "modulo2", "modulo3", "modulo4", "modulo6"},
        "menu": [
            {"label": "Flota", "url": "/fleet/catalogo"},
            {"label": "Mis Rentas", "url": "/rentals/"},
            {"label": "Facturación", "url": "/billing/"},
        ],
    },
    "asesor": {
        "destino_login": "/fleet/catalogo",
        "modulos": {"modulo1", "modulo2", "modulo3", "modulo4", "modulo5", "modulo6", "modulo7"},
        "menu": [
            {"label": "Flota", "url": "/fleet/catalogo"},
            {"label": "Clientes", "url": "/costumers/"},
            {"label": "Rentas", "url": "/rentals/"},
            {"label": "Facturación", "url": "/billing/"},
        ],
    },
    "inspector": {
        "destino_login": "/inspecciones/vista",
        "modulos": {"modulo1", "modulo5"},
        "menu": [
            {"label": "Inspecciones", "url": "/inspecciones/vista"},
        ],
    },
    "admin": {
        "destino_login": "/fleet/admin",
        "modulos": {"modulo1", "modulo2", "modulo3", "modulo4", "modulo5", "modulo6", "modulo7"},
        "menu": [
            {"label": "Flota", "url": "/fleet/admin"},
            {"label": "Clientes", "url": "/costumers/"},
            {"label": "Rentas", "url": "/rentals/"},
            {"label": "Inspecciones", "url": "/inspecciones/vista"},
            {"label": "Facturación", "url": "/facturacion/"},
            {"label": "Reportes", "url": "/reportes/"},
        ],
    },
    "gerente": {
        "destino_login": "/fleet/admin",
        "modulos": {"modulo1", "modulo2", "modulo3", "modulo4", "modulo5", "modulo6", "modulo7"},
        "menu": [
            {"label": "Flota", "url": "/fleet/admin"},
            {"label": "Clientes", "url": "/costumers/"},
            {"label": "Rentas", "url": "/rentals/"},
            {"label": "Inspecciones", "url": "/inspecciones/vista"},
            {"label": "Facturación", "url": "/facturacion/"},
            {"label": "Reportes", "url": "/reportes/"},
        ],
    },
}

DEFAULT_CONFIG = {
    "destino_login": "/acceso/login",
    "modulos": {"modulo1"},
    "menu": [
        {"label": "Iniciar sesión", "url": "/acceso/login"},
        {"label": "Registrarse", "url": "/acceso/registro"},
    ],
}


def obtener_rol_actual() -> str | None:
    rol = session.get("rol")
    if not rol:
        return None
    return str(rol).strip().lower()


def obtener_config_rol(rol: str | None) -> dict:
    if not rol:
        return DEFAULT_CONFIG
    return ROLES_CONFIG.get(str(rol).strip().lower(), DEFAULT_CONFIG)


def tiene_acceso_modulo(modulo: str, rol: str | None = None) -> bool:
    rol_efectivo = rol if rol is not None else obtener_rol_actual()
    config = obtener_config_rol(rol_efectivo)
    return modulo in config["modulos"]
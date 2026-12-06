from flask import flash, jsonify, redirect, request, session, url_for

# Roles que guarda el login en session["rol"]
STAFF = ("admin", "gerente", "asesor", "inspector")
ADMINS = ("admin", "gerente")
OFICINA = ("admin", "gerente", "asesor")  # todo el personal menos el inspector
GERENTE = ("gerente",)


def rol_actual():
    return session.get("rol")


def es_cliente():
    return session.get("rol") == "cliente"


def requiere_rol(roles=None, json=False):
    # Se llama desde before_request de cada blueprint.
    # Devuelve una respuesta (redirect o error) si el usuario no puede entrar, o None si sí puede.
    rol = session.get("rol")

    if not rol:
        if json:
            return jsonify({"error": "Inicia sesión para continuar."}), 401
        flash("Inicia sesión para continuar.", "warning")
        siguiente = request.full_path if request.query_string else request.path
        return redirect(url_for("auth.vista_login", next=siguiente))

    if roles and rol not in roles:
        if json:
            return jsonify({"error": "No tienes permisos para esta acción."}), 403
        flash("No tienes permisos para acceder a esa página.", "warning")
        destino = "insp_bp.vista" if rol == "inspector" else "fleet.vista_catalogo"
        return redirect(url_for(destino))

    return None
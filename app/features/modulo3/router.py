import pymysql
from flask import Blueprint, jsonify, render_template, request, session
from pydantic import ValidationError
from app.core.docs import spec
from app.core.sesion import ADMINS, requiere_rol
from .schemas import ClienteCreate, ClienteUpdate
from .service import (
    actualizar_cliente, crear_cliente, eliminar_cliente, eliminar_tarjeta,
    listar_clientes, obtener_catalogos, obtener_detalle_cliente,
)

cust_bp = Blueprint("costumers", __name__, url_prefix="/costumers", template_folder="templates", static_folder="static")


@cust_bp.before_request
def revisar_permisos():
    # Solo personal de administracion
    es_api = request.path != "/costumers/vista"
    return requiere_rol(("admin", "gerente", "asesor"), json=es_api)


def _error(exc):
    # Traductor de errores de validacion y de MySQL
    if isinstance(exc, ValidationError):
        return jsonify({"error": "; ".join(err["msg"] for err in exc.errors())}), 400
    numero = exc.args[0]
    if numero == 1062 and "numero_Licencia" in exc.args[1]:
        return jsonify({"error": "Ese número de licencia ya está registrado a otro cliente."}), 409
    if numero == 1062:
        return jsonify({"error": "Ya existe un cliente con ese RTN o correo."}), 409
    if numero == 1451:
        return jsonify({"error": "No se puede eliminar: tiene contratos o pagos registrados."}), 409
    if numero == 1452:
        return jsonify({"error": "El tipo, estado, banco, marca o categoría indicado no existe."}), 400
    return jsonify({"error": f"Error de base de datos: {exc.args[1]}"}), 500


@cust_bp.get("/vista")
def vista_clientes():
    return render_template("clientes.html", puede_eliminar=session.get("rol") in ADMINS)


@cust_bp.get("/")
@spec.validate(tags=["Clientes"])
def get_clientes():
    return jsonify(listar_clientes())


@cust_bp.get("/catalogos")
@spec.validate(tags=["Clientes"])
def get_catalogos():
    # Bancos, marcas y tipos de tarjeta y categorias de licencia
    return jsonify(obtener_catalogos())


@cust_bp.get("/<int:id_cliente>")
@spec.validate(tags=["Clientes"])
def get_cliente(id_cliente):
    cliente = obtener_detalle_cliente(id_cliente)
    if not cliente:
        return jsonify({"error": "Cliente no encontrado"}), 404
    return jsonify(cliente)


@cust_bp.post("/")
@spec.validate(tags=["Clientes"])
def post_cliente():
    try:
        datos = ClienteCreate(**(request.get_json(silent=True) or {}))
        return jsonify(crear_cliente(datos)), 201
    except (ValidationError, pymysql.MySQLError) as exc:
        return _error(exc)


@cust_bp.put("/<int:id_cliente>")
@spec.validate(tags=["Clientes"])
def put_cliente(id_cliente):
    try:
        datos = ClienteUpdate(**(request.get_json(silent=True) or {}))
        actualizado = actualizar_cliente(id_cliente, datos)
    except (ValidationError, pymysql.MySQLError) as exc:
        return _error(exc)
    if not actualizado:
        return jsonify({"error": "Cliente no encontrado"}), 404
    return jsonify(actualizado)


@cust_bp.delete("/<int:id_cliente>")
@spec.validate(tags=["Clientes"])
def delete_cliente(id_cliente):
    # El asesor puede consultar, crear y editar clientes, pero no eliminarlos
    resp = requiere_rol(ADMINS, json=True)
    if resp:
        return resp
    try:
        if not eliminar_cliente(id_cliente):
            return jsonify({"error": "Cliente no encontrado"}), 404
    except pymysql.MySQLError as exc:
        return _error(exc)
    return jsonify({"mensaje": "Cliente eliminado correctamente"})


@cust_bp.delete("/<int:id_cliente>/tarjetas/<int:id_tarjeta>")
@spec.validate(tags=["Clientes"])
def delete_tarjeta(id_cliente, id_tarjeta):
    resp = requiere_rol(ADMINS, json=True)
    if resp:
        return resp
    try:
        if not eliminar_tarjeta(id_cliente, id_tarjeta):
            return jsonify({"error": "Tarjeta no encontrada"}), 404
    except pymysql.MySQLError as exc:
        return _error(exc)
    return jsonify({"mensaje": "Tarjeta eliminada correctamente"})
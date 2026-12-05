"""Endpoints de gestion de Clientes"""

from pydantic import ValidationError
from flask import Blueprint, jsonify, request, render_template

from app.core.docs import spec
from app.features.modulo3.schemas import ClienteCreate, ClienteUpdate
from app.features.modulo3.service import (
    actualizar_cliente,
    crear_cliente,
    eliminar_cliente,
    listar_clientes,
    obtener_cliente_por_id,
)

cust_bp = Blueprint(
    "costumers",
    __name__,
    url_prefix="/costumers",
    template_folder="templates",
    static_folder="static",
)

@cust_bp.get("/")
@spec.validate(tags=["Clientes"])
def get_clientes():
    """Lista todos los clientes registrados."""
    clientes = listar_clientes()
    return jsonify(clientes), 200

@cust_bp.get("/<int:id_cliente>")
@spec.validate(tags=["Clientes"])
def get_cliente(id_cliente: int):
    """Obtiene un cliente por su id."""
    cliente = obtener_cliente_por_id(id_cliente)
    if not cliente:
        return jsonify({"error": "Cliente no encontrado"}), 404
    return jsonify(cliente), 200

@cust_bp.post("/")
@spec.validate(tags=["Clientes"])
def post_cliente():
    """crea un nuevo cliente validando el cuerpo con Pydantic."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "se requiere un cuerpo JSON valido"}), 400

    try:
        datos_validados = ClienteCreate(**data)
        nuevo_cliente = crear_cliente(datos_validados)
        return jsonify(nuevo_cliente), 201
    except ValidationError as exc:
        return jsonify({"error": "Error de validacion", "detalles": exc.errors()}), 400
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@cust_bp.put("/<int:id_cliente>")
@spec.validate(tags=["Clientes"])
def put_cliente(id_cliente: int):
    """Actualiza un cliente existente por su id."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "se requiere un cuerpo JSON valido"}), 400

    try:
        datos_validados = ClienteUpdate(**data)
        cliente_actualizado = actualizar_cliente(id_cliente, datos_validados)
        if not cliente_actualizado:
            return jsonify({"error": "Cliente no encontrado"}), 404
        return jsonify(cliente_actualizado), 200
    except ValidationError as exc:
        return jsonify({"error": "Error de validacion", "detalles": exc.errors()}), 400
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@cust_bp.delete("/<int:id_cliente>")
@spec.validate(tags=["Clientes"])
def delete_cliente(id_cliente: int):
    """Elimina un cliente por su id."""
    try:
        eliminado = eliminar_cliente(id_cliente)
        if not eliminado:
            return jsonify({"error": "Cliente no encontrado"}), 404
        return jsonify({"mensaje": "Cliente eliminado correctamente"}), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@cust_bp.get("/vista")
def vista_clientes():
    return render_template("clientes.html")
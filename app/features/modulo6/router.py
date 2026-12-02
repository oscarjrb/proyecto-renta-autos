"""Endpoints de gestion de Facturacion"""

import logging
import pymysql
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from app.core.docs import spec

from app.features.modulo4 import service as cot_service
from . import service
from .schemas import ErrorFacturacion, leer_solicitud_factura

log = logging.getLogger(__name__)

bill_bp = Blueprint(
    "billing",
    __name__,
    url_prefix="/facturacion",
    template_folder="templates",
)

URL_LOGIN = "/login" # Cambiar por la ruta real cuando este el login

def _revisar_sesion():
    #session["id_usuario"] = 1  # Solo para pruebas (Admin)
    #session["id_usuario"] = 5  # Solo para pruebas (Cliente)
    if not session.get("id_usuario"):
        flash("Inicia sesión para continuar.", "warning")
        return redirect(URL_LOGIN)

    usuario_actual = session["id_usuario"]
    if session.get("_nombre_para_usuario") != usuario_actual:
        session["nombre_usuario"] = cot_service.obtener_nombre_usuario(usuario_actual) or "Usuario"
        session["_nombre_para_usuario"] = usuario_actual
    return None

@bill_bp.get("/")
@spec.validate(tags=["Facturacion"])
def index():
    resp_login = _revisar_sesion()
    if resp_login is not None:
        return resp_login

    if cot_service.obtener_rol_usuario(session.get("id_usuario")) == "cliente":
        flash("No tienes acceso al listado general de facturación.", "warning")
        return redirect(url_for("modulo4.mis_contratos"))

    contratos = service.listar_contratos_facturacion()
    return render_template("fac_listado.html", contratos=contratos)

@bill_bp.get("/contrato/<int:id_contrato>")
def factura_contrato(id_contrato):
    resp_login = _revisar_sesion()
    if resp_login is not None:
        return resp_login

    datos = service.obtener_vista_facturacion(id_contrato)
    if datos is None:
        abort(404)

    cliente_sesion = cot_service.obtener_cliente_por_usuario(session.get("id_usuario"))
    if cliente_sesion is not None and datos["contrato"]["id_Cliente"] != cliente_sesion["id_Cliente"]:
        flash("No puedes consultar facturas de otro cliente.", "danger")
        return redirect(url_for("modulo4.mis_contratos"))

    datos["es_cliente"] = cliente_sesion is not None
    datos["catalogos"] = service.obtener_catalogos_tarjeta()
    return render_template("fac_contrato.html", **datos)

@bill_bp.post("/contrato/<int:id_contrato>/emitir")
def emitir_factura(id_contrato):
    resp_login = _revisar_sesion()
    if resp_login is not None:
        return resp_login

    try:
        datos_previos = service.obtener_vista_facturacion(id_contrato)
        if datos_previos is None:
            abort(404)

        cliente_sesion = cot_service.obtener_cliente_por_usuario(session.get("id_usuario"))
        es_cliente = cliente_sesion is not None

        if es_cliente and datos_previos["contrato"]["id_Cliente"] != cliente_sesion["id_Cliente"]:
            flash("No puedes emitir o modificar facturas de otro cliente.", "danger")
            return redirect(url_for("modulo4.mis_contratos"))

        form_data = dict(request.form)
        if es_cliente:
            form_data["cai"] = datos_previos["cai"]
            form_data["monto_seguros"] = str(datos_previos["desglose"]["seguros"])
            form_data["monto_multas"] = str(datos_previos["desglose"]["multas"])
            form_data["motivo_multas"] = datos_previos["motivo_multas"]
            form_data["accion_deposito"] = "devolver"
            form_data["monto_deducido_deposito"] = "0.00"
            form_data["observacion_deposito"] = datos_previos["observacion_deposito"]
            form_data["marcar_pagado"] = "1"

        solicitud = leer_solicitud_factura(id_contrato, form_data, es_cliente=es_cliente)
        resultado = service.emitir_factura_legal(solicitud, session["id_usuario"])
        resultado["es_cliente"] = es_cliente
        resultado["catalogos"] = service.obtener_catalogos_tarjeta()
        flash(
            f"Factura legal {resultado['correlativo_sar']} emitida para el contrato #{id_contrato}.",
            "success",
        )
        return render_template("fac_contrato.html", **resultado)
    except ErrorFacturacion as err:
        flash(str(err), "danger")
        return redirect(url_for("billing.factura_contrato", id_contrato=id_contrato))
    except pymysql.MySQLError:
        log.exception("Error al emitir factura SAR para contrato #%s", id_contrato)
        flash("No se pudo registrar la factura en la base de datos.", "danger")
        return redirect(url_for("billing.factura_contrato", id_contrato=id_contrato))
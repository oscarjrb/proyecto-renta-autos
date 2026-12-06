import logging
import pymysql
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from app.core.sesion import es_cliente, requiere_rol
from app.features.modulo4.service import obtener_cliente_por_usuario
from . import service
from .schemas import ErrorFacturacion, leer_solicitud_deposito, leer_solicitud_factura

log = logging.getLogger(__name__)

bill_bp = Blueprint("billing", __name__, url_prefix="/facturacion", template_folder="templates", static_folder="static")


@bill_bp.before_request
def revisar_sesion():
    return requiere_rol(("admin", "gerente", "asesor", "cliente"))


def _datos_contrato(id_contrato):
    datos = service.obtener_vista_facturacion(id_contrato)
    if datos is None:
        abort(404)
    if es_cliente():
        cliente = obtener_cliente_por_usuario(session["usuario_id"])
        if cliente is None or datos["contrato"]["id_Cliente"] != cliente["id_Cliente"]:
            abort(403)
    datos["es_cliente"] = es_cliente()
    datos["catalogos"] = service.obtener_catalogos_tarjeta()
    return datos


@bill_bp.get("/")
def index():
    if es_cliente():
        return redirect(url_for("modulo4.mis_contratos"))
    return render_template("fac_listado.html", contratos=service.listar_contratos_facturacion())


@bill_bp.get("/contrato/<int:id_contrato>")
def factura_contrato(id_contrato):
    return render_template("fac_contrato.html", **_datos_contrato(id_contrato))


@bill_bp.post("/contrato/<int:id_contrato>/deposito")
def cobrar_deposito(id_contrato):
    _datos_contrato(id_contrato)  # Revisa que exista y que sea del cliente
    try:
        solicitud = leer_solicitud_deposito(id_contrato, request.form, es_cliente=es_cliente())
        deposito = service.cobrar_deposito_garantia(solicitud, session["usuario_id"])
        flash(f"Depósito de garantía (L. {deposito:.2f}) cobrado. El contrato #{id_contrato} ahora está Activo.", "success")
    except ErrorFacturacion as err:
        flash(str(err), "danger")
    except pymysql.MySQLError:
        log.exception("Error al cobrar el depósito del contrato #%s", id_contrato)
        flash("No se pudo registrar el cobro del depósito de garantía.", "danger")
    return redirect(url_for("billing.factura_contrato", id_contrato=id_contrato))


@bill_bp.post("/contrato/<int:id_contrato>/emitir")
def emitir_factura(id_contrato):
    if es_cliente():
        abort(403)

    catalogos = _datos_contrato(id_contrato)["catalogos"]
    try:
        solicitud = leer_solicitud_factura(id_contrato, request.form)
        resultado = service.emitir_factura_legal(solicitud, session["usuario_id"])
        flash(f"Factura {resultado['correlativo_sar']} emitida para el contrato #{id_contrato}.", "success")
        return render_template("fac_contrato.html", es_cliente=False, catalogos=catalogos, **resultado)
    except ErrorFacturacion as err:
        flash(str(err), "danger")
    except pymysql.MySQLError:
        log.exception("Error al emitir la factura del contrato #%s", id_contrato)
        flash("No se pudo registrar la factura en la base de datos.", "danger")
    return redirect(url_for("billing.factura_contrato", id_contrato=id_contrato))
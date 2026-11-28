"""Modulo 4 - Rutas web y endpoints JSON"""

import logging
import pymysql
from flask import (
    Blueprint,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from spectree import Response

from app.core.docs import spec
from . import service
from .schemas import (
    ClienteQuery,
    ClienteResponse,
    ErrorCotizacion,
    ErrorResponse,
    VehiculosQuery,
    VehiculosResponse,
    leer_solicitud_formulario,
)

log = logging.getLogger(__name__)

rent_bp = Blueprint(
    "modulo4",
    __name__,
    url_prefix="/cotizaciones",
    template_folder="templates",
    static_folder="static",
)

URL_LOGIN = "/login"  # Cambiar por la ruta real cuando este el login

def revisar_sesion():
    # session["id_usuario"] = 1  # Solo para hacer la prueba
    # Verifica que exista un usuario en sesion antes de entrar
    if not session.get("id_usuario"):
        if request.path.startswith(rent_bp.url_prefix + "/api/"):
            return jsonify(error="Tu sesion expiro. Inicia sesion de nuevo."), 401
        flash("Inicia sesion para continuar.", "warning")
        return redirect(URL_LOGIN)
    return None

# --- Pantallas HTML ---
@rent_bp.get("/")
def listado():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    estado = request.args.get("estado", "").strip()
    rtn = request.args.get("rtn", "").strip()
    cotizaciones = service.listar_cotizaciones(estado=estado or None, rtn=rtn or None)
    return render_template(
        "cot_listado.html",
        cotizaciones=cotizaciones,
        estado_filtro=estado,
        rtn_filtro=rtn,
    )

@rent_bp.post("/<int:id_contrato>/eliminar")
def eliminar_cotizacion(id_contrato):
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    try:
        service.eliminar_cotizacion_borrador(id_contrato)
        flash(f"Cotización #{id_contrato} eliminada (marcada como Cancelada).", "success")
    except ErrorCotizacion as err:
        flash(str(err), "danger")
    except pymysql.MySQLError:
        log.exception("Error al eliminar la cotizacion #%s", id_contrato)
        flash("No se pudo eliminar la cotizacion. Intenta de nuevo.", "danger")

    return redirect(url_for("modulo4.listado"))

@rent_bp.get("/nueva")
def nueva():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    datos = service.datos_formulario()
    return render_template(
        "cot_nueva.html",
        sucursales=datos["sucursales"],
        categorias=datos["categorias"],
        url_login=URL_LOGIN,
    )

@rent_bp.post("/calcular")
def calcular():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    try:
        solicitud = leer_solicitud_formulario(request.form)
        cotizacion = service.cotizar(solicitud)
    except ErrorCotizacion as err:
        flash(str(err), "danger")
        return redirect(url_for("modulo4.nueva"))
    except pymysql.MySQLError:
        log.exception("Error al calcular la cotizacion")
        flash("No se pudo calcular la cotizacion. Intenta de nuevo.", "danger")
        return redirect(url_for("modulo4.nueva"))
    return render_template("cot_resumen.html", cot=cotizacion, datos=solicitud)

@rent_bp.post("/contrato")
def abrir_contrato():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    try:
        solicitud = leer_solicitud_formulario(request.form)
        id_contrato = service.abrir_contrato(solicitud, session["id_usuario"])
    except ErrorCotizacion as err:
        flash(str(err), "danger")
        return redirect(url_for("modulo4.nueva"))
    except pymysql.MySQLError:
        log.exception("Error al abrir el contrato")
        flash("No se pudo abrir el contrato. Intenta de nuevo.", "danger")
        return redirect(url_for("modulo4.nueva"))
    flash(f"Contrato #{id_contrato} creado correctamente.", "success")
    return redirect(url_for("modulo4.ver_contrato", id_contrato=id_contrato))

@rent_bp.get("/contrato/<int:id_contrato>")
def ver_contrato(id_contrato):
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    contrato = service.obtener_contrato(id_contrato)
    if contrato is None:
        abort(404)
    return render_template("cot_contrato.html", c=contrato)

# --- Endpoints JSON ---
@rent_bp.get("/api/cliente")
@spec.validate(
    query=ClienteQuery,
    resp=Response(
        HTTP_200=ClienteResponse,
        HTTP_401=ErrorResponse,
        HTTP_404=ErrorResponse,
    ),
    tags=["Cotizaciones"],
)
def api_cliente():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    rtn = request.context.query.rtn.strip()
    cliente = service.buscar_cliente_por_rtn(rtn)
    if cliente is None:
        return jsonify(error="No existe un cliente con ese RTN."), 404
    return jsonify(cliente)

@rent_bp.get("/api/vehiculos")
@spec.validate(
    query=VehiculosQuery,
    resp=Response(
        HTTP_200=VehiculosResponse,
        HTTP_400=ErrorResponse,
        HTTP_401=ErrorResponse,
    ),
    tags=["Cotizaciones"],
)
def api_vehiculos():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    query = request.context.query
    try:
        resultado = service.listar_vehiculos(
            query.inicio,
            query.fin,
            categoria=query.categoria,
        )
        return jsonify(resultado)
    except ErrorCotizacion as err:
        return jsonify(error=str(err)), 400
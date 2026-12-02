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

URL_LOGIN = "/acceso/login"


def _obtener_id_usuario_sesion():
    return session.get("usuario_id") or session.get("id_usuario")


def _obtener_rol_sesion():
    rol_sesion = session.get("rol")
    if rol_sesion:
        return str(rol_sesion).strip().lower()
    uid = _obtener_id_usuario_sesion()
    if uid is None:
        return None
    rol_bd = service.obtener_rol_usuario(uid)
    return str(rol_bd).strip().lower() if rol_bd else None


def revisar_sesion():
    uid = _obtener_id_usuario_sesion()
    if not uid:
        if request.path.startswith(rent_bp.url_prefix + "/api/"):
            return jsonify(error="Tu sesion expiro. Inicia sesion de nuevo."), 401
        flash("Inicia sesion para continuar.", "warning")
        return redirect(URL_LOGIN)

    if session.get("_nombre_para_usuario") != uid:
        session["nombre_usuario"] = service.obtener_nombre_usuario(uid) or "Usuario"
        session["_nombre_para_usuario"] = uid
    return None


def _es_cliente_sesion():
    return _obtener_rol_sesion() == "cliente"


# --- Pantallas HTML ---
@rent_bp.get("/")
def listado():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    if _es_cliente_sesion():
        flash("Como cliente solo puedes ver tus propias cotizaciones y contratos.", "warning")
        return redirect(url_for("modulo4.mis_contratos"))

    estado = request.args.get("estado", "").strip()
    rtn = request.args.get("rtn", "").strip()
    cotizaciones = service.listar_cotizaciones(estado=estado or None, rtn=rtn or None)
    return render_template(
        "cot_listado.html",
        cotizaciones=cotizaciones,
        estado_filtro=estado,
        rtn_filtro=rtn,
    )


@rent_bp.get("/cliente/nueva")
def nueva_cliente():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    uid = _obtener_id_usuario_sesion()
    cliente_sesion = service.obtener_cliente_por_usuario(uid)
    if cliente_sesion is None:
        flash("Tu usuario no tiene un perfil de cliente vinculado.", "warning")
        return redirect(url_for("modulo4.nueva"))

    datos = service.datos_formulario()
    return render_template(
        "cot_cliente_nueva.html",
        cliente_sesion=cliente_sesion,
        sucursales=datos["sucursales"],
        categorias=datos["categorias"],
        url_login=URL_LOGIN,
    )


@rent_bp.get("/mis-contratos")
def mis_contratos():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    uid = _obtener_id_usuario_sesion()
    cliente_sesion = service.obtener_cliente_por_usuario(uid)
    if cliente_sesion is None:
        flash("No se encontró un cliente asociado a tu sesión.", "warning")
        return redirect(url_for("modulo4.listado"))

    estado = request.args.get("estado", "").strip()
    cotizaciones = service.listar_cotizaciones_cliente(
        cliente_sesion["id_Cliente"],
        estado=estado or None,
    )
    return render_template(
        "cot_mis_contratos.html",
        cotizaciones=cotizaciones,
        cliente_info=cliente_sesion,
        estado_filtro=estado,
    )


@rent_bp.post("/<int:id_contrato>/eliminar")
def eliminar_cotizacion(id_contrato):
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    if _es_cliente_sesion():
        flash("No tienes permisos para eliminar cotizaciones desde aquí.", "danger")
        return redirect(url_for("modulo4.mis_contratos"))

    try:
        service.eliminar_cotizacion_borrador(id_contrato)
        flash(f"Cotización #{id_contrato} eliminada (marcada como Cancelada).", "success")
    except ErrorCotizacion as err:
        flash(str(err), "danger")
    except pymysql.MySQLError:
        log.exception("Error al eliminar la cotizacion #%s", id_contrato)
        flash("No se pudo eliminar la cotización. Intenta de nuevo.", "danger")

    return redirect(url_for("modulo4.listado"))


@rent_bp.get("/nueva")
def nueva():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    if _es_cliente_sesion():
        id_vehiculo = request.args.get("id_vehiculo")
        if id_vehiculo:
            return redirect(url_for("modulo4.nueva_cliente", id_vehiculo=id_vehiculo))
        return redirect(url_for("modulo4.nueva_cliente"))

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
        uid = _obtener_id_usuario_sesion()
        cliente_sesion = service.obtener_cliente_por_usuario(uid)
        if cliente_sesion is not None and solicitud.id_cliente != cliente_sesion["id_Cliente"]:
            flash("Solo puedes cotizar con tu propio perfil de cliente.", "danger")
            return redirect(url_for("modulo4.nueva_cliente"))

        cotizacion = service.cotizar(solicitud)
    except ErrorCotizacion as err:
        flash(str(err), "danger")
        destino = "modulo4.nueva_cliente" if _es_cliente_sesion() else "modulo4.nueva"
        return redirect(url_for(destino))
    except pymysql.MySQLError:
        log.exception("Error al calcular la cotizacion")
        flash("No se pudo calcular la cotizacion. Intenta de nuevo.", "danger")
        destino = "modulo4.nueva_cliente" if _es_cliente_sesion() else "modulo4.nueva"
        return redirect(url_for(destino))
    return render_template("cot_resumen.html", cot=cotizacion, datos=solicitud)


@rent_bp.post("/contrato")
def abrir_contrato():
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    try:
        solicitud = leer_solicitud_formulario(request.form)
        uid = _obtener_id_usuario_sesion()
        id_contrato = service.abrir_contrato(solicitud, uid)
    except ErrorCotizacion as err:
        flash(str(err), "danger")
        destino = "modulo4.nueva_cliente" if _es_cliente_sesion() else "modulo4.nueva"
        return redirect(url_for(destino))
    except pymysql.MySQLError:
        log.exception("Error al abrir el contrato")
        flash("No se pudo abrir el contrato. Intenta de nuevo.", "danger")
        destino = "modulo4.nueva_cliente" if _es_cliente_sesion() else "modulo4.nueva"
        return redirect(url_for(destino))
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

    uid = _obtener_id_usuario_sesion()
    cliente_sesion = service.obtener_cliente_por_usuario(uid)
    if cliente_sesion is not None and contrato["id_Cliente"] != cliente_sesion["id_Cliente"]:
        flash("No puedes consultar contratos de otro cliente.", "danger")
        return redirect(url_for("modulo4.mis_contratos"))

    return render_template("cot_contrato.html", c=contrato, es_cliente=(cliente_sesion is not None))


@rent_bp.route("/contrato/<int:id_contrato>/editar", methods=["GET", "POST"])
def editar_contrato(id_contrato):
    respuesta_login = revisar_sesion()
    if respuesta_login is not None:
        return respuesta_login

    if _es_cliente_sesion():
        flash("Los clientes no pueden editar estados de contratos.", "danger")
        return redirect(url_for("modulo4.mis_contratos"))

    if request.method == "POST":
        try:
            id_estado = int(request.form.get("id_estado_contrato", ""))
            id_sucursal = int(request.form.get("id_sucursal_devolucion", ""))
            service.actualizar_contrato_admin(id_contrato, id_estado, id_sucursal)
            flash(f"Contrato #{id_contrato} actualizado correctamente.", "success")
            return redirect(url_for("modulo4.listado"))
        except ValueError:
            flash("Selecciona un estado y sucursal válidos.", "danger")
        except ErrorCotizacion as err:
            flash(str(err), "danger")
        except pymysql.MySQLError:
            log.exception("Error al actualizar el contrato #%s", id_contrato)
            flash("No se pudo actualizar el contrato.", "danger")

    datos = service.obtener_contrato_edicion(id_contrato)
    if datos is None:
        abort(404)

    return render_template(
        "cot_editar.html",
        c=datos["contrato"],
        estados=datos["estados"],
        sucursales=datos["sucursales"],
    )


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
    uid = _obtener_id_usuario_sesion()
    cliente_sesion = service.obtener_cliente_por_usuario(uid)
    if cliente_sesion is not None and rtn != cliente_sesion["rtn"]:
        return jsonify(error="Solo puedes consultar tu propio RTN."), 403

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
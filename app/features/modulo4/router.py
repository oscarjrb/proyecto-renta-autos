import logging
import pymysql
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, session, url_for
from spectree import Response
from app.core.docs import spec
from app.core.sesion import es_cliente, requiere_rol, rol_actual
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

rent_bp = Blueprint("modulo4", __name__, url_prefix="/cotizaciones", template_folder="templates", static_folder="static")


@rent_bp.before_request
def revisar_sesion():
    return requiere_rol(("admin", "gerente", "asesor", "cliente"), json=request.path.startswith("/cotizaciones/api/"))


def _cliente_sesion():
    if not es_cliente():
        return None
    return service.obtener_cliente_por_usuario(session["usuario_id"])


def _volver_al_formulario():
    return redirect(url_for("modulo4.nueva"))


def _volver_al_listado():
    return redirect(url_for("modulo4.mis_contratos" if es_cliente() else "modulo4.listado"))


@rent_bp.get("/")
def listado():
    if es_cliente():
        return redirect(url_for("modulo4.mis_contratos"))

    estado = request.args.get("estado", "").strip()
    rtn = request.args.get("rtn", "").strip()
    cotizaciones = service.listar_cotizaciones(estado=estado, rtn=rtn)
    return render_template("cot_listado.html", cotizaciones=cotizaciones, estado_filtro=estado, rtn_filtro=rtn)


@rent_bp.get("/mis-contratos")
def mis_contratos():
    cliente = _cliente_sesion()
    if cliente is None:
        return redirect(url_for("modulo4.listado"))

    estado = request.args.get("estado", "").strip()
    cotizaciones = service.listar_cotizaciones(estado=estado, id_cliente=cliente["id_Cliente"])
    return render_template("cot_mis_contratos.html", cotizaciones=cotizaciones, cliente_info=cliente, estado_filtro=estado)


@rent_bp.get("/nueva")
def nueva():
    id_vehiculo = request.args.get("id_vehiculo", "").strip()
    datos = service.datos_formulario()
    return render_template(
        "cot_nueva.html",
        cliente_sesion=_cliente_sesion(),
        sucursales=datos["sucursales"],
        categorias=datos["categorias"],
        id_vehiculo_preseleccionado=int(id_vehiculo) if id_vehiculo.isdigit() else None,
        url_login=url_for("auth.vista_login"),
    )


@rent_bp.post("/calcular")
def calcular():
    try:
        solicitud = leer_solicitud_formulario(request.form)
        cliente = _cliente_sesion()
        if cliente is not None and solicitud.id_cliente != cliente["id_Cliente"]:
            flash("Solo puedes cotizar con tu propio perfil de cliente.", "danger")
            return _volver_al_formulario()

        cotizacion = service.cotizar(solicitud)
        return render_template("cot_resumen.html", cot=cotizacion, datos=solicitud)
    except ErrorCotizacion as err:
        flash(str(err), "danger")
    except pymysql.MySQLError:
        log.exception("Error al calcular la cotizacion")
        flash("No se pudo calcular la cotizacion. Intenta de nuevo.", "danger")
    return _volver_al_formulario()


@rent_bp.post("/contrato")
def abrir_contrato():
    try:
        solicitud = leer_solicitud_formulario(request.form)
        id_contrato = service.abrir_contrato(solicitud, session["usuario_id"])
        flash(f"Contrato #{id_contrato} creado en estado Borrador.", "success")
        return _volver_al_listado()
    except ErrorCotizacion as err:
        flash(str(err), "danger")
    except pymysql.MySQLError:
        log.exception("Error al abrir el contrato")
        flash("No se pudo abrir el contrato. Intenta de nuevo.", "danger")
    return _volver_al_formulario()


@rent_bp.post("/<int:id_contrato>/eliminar")
def eliminar_cotizacion(id_contrato):
    if rol_actual() == "asesor":
        flash("Solo un administrador o gerente puede eliminar cotizaciones.", "danger")
        return _volver_al_listado()

    cliente = _cliente_sesion()
    if cliente is not None:
        contrato = service.obtener_contrato(id_contrato)
        if contrato is None or contrato["id_Cliente"] != cliente["id_Cliente"]:
            flash("No puedes eliminar cotizaciones de otro cliente.", "danger")
            return _volver_al_listado()

    try:
        service.eliminar_cotizacion_borrador(id_contrato)
        flash(f"Cotización #{id_contrato} eliminada (marcada como Cancelada).", "success")
    except ErrorCotizacion as err:
        flash(str(err), "danger")
    except pymysql.MySQLError:
        log.exception("Error al eliminar la cotizacion #%s", id_contrato)
        flash("No se pudo eliminar la cotización. Intenta de nuevo.", "danger")
    return _volver_al_listado()


@rent_bp.route("/contrato/<int:id_contrato>/editar", methods=["GET", "POST"])
def editar_contrato(id_contrato):
    if rol_actual() == "asesor":
        flash("Solo un administrador o gerente puede cambiar el estado de un contrato.", "danger")
        return redirect(url_for("modulo4.listado"))

    if es_cliente():
        flash("Los clientes no pueden editar estados de contratos.", "danger")
        return redirect(url_for("modulo4.mis_contratos"))

    if request.method == "POST":
        try:
            id_estado = int(request.form.get("id_estado_contrato", ""))
            id_sucursal = int(request.form.get("id_sucursal_devolucion", ""))
            service.actualizar_contrato_admin(id_contrato, id_estado, id_sucursal)
            flash(f"Contrato #{id_contrato} actualizado correctamente.", "success")
        except ValueError:
            flash("Selecciona un estado y sucursal válidos.", "danger")
        except ErrorCotizacion as err:
            flash(str(err), "danger")
        except pymysql.MySQLError:
            log.exception("Error al actualizar el contrato #%s", id_contrato)
            flash("No se pudo actualizar el contrato.", "danger")
        return redirect(url_for("modulo4.listado"))

    datos = service.obtener_contrato_edicion(id_contrato)
    if datos is None:
        abort(404)
    return render_template("cot_editar_form.html", **datos)


@rent_bp.get("/api/cliente")
@spec.validate(
    query=ClienteQuery,
    resp=Response(HTTP_200=ClienteResponse, HTTP_401=ErrorResponse, HTTP_403=ErrorResponse, HTTP_404=ErrorResponse),
    tags=["Cotizaciones"],
)
def api_cliente():
    rtn = request.context.query.rtn.strip()
    cliente_sesion = _cliente_sesion()
    if cliente_sesion is not None and rtn != cliente_sesion["rtn"]:
        return jsonify(error="Solo puedes consultar tu propio RTN."), 403

    cliente = service.buscar_cliente_por_rtn(rtn)
    if cliente is None:
        return jsonify(error="No existe un cliente con ese RTN."), 404
    return jsonify(cliente)


@rent_bp.get("/api/vehiculos")
@spec.validate(
    query=VehiculosQuery,
    resp=Response(HTTP_200=VehiculosResponse, HTTP_400=ErrorResponse, HTTP_401=ErrorResponse),
    tags=["Cotizaciones"],
)
def api_vehiculos():
    query = request.context.query
    try:
        return jsonify(service.listar_vehiculos(query.inicio, query.fin, categoria=query.categoria))
    except ErrorCotizacion as err:
        return jsonify(error=str(err)), 400
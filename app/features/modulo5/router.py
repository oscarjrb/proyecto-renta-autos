from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from pydantic import ValidationError
from app.core.sesion import STAFF, requiere_rol
from . import service
from .schemas import InspeccionCreate, InspeccionUpdate

insp_bp = Blueprint("insp_bp", __name__, url_prefix="/inspecciones", template_folder="templates", static_folder="static")


@insp_bp.before_request
def revisar_permisos():
    # Cualquier empleado puede ver y registrar inspecciones, los clientes no
    return requiere_rol(STAFF)


def _es_admin():
    return session.get("rol") == "admin"


def _leer_formulario(incluir_ids=False):
    datos = {
        "id_Tipo_Inspeccion": request.form.get("id_Tipo_Inspeccion"),
        "kilometraje": request.form.get("kilometraje"),
        "nivel_Combustible": request.form.get("nivel_Combustible"),
        "observaciones": (request.form.get("observaciones") or "").strip() or None,
    }
    if incluir_ids:
        datos["id_Contrato"] = request.form.get("id_Contrato")
        datos["id_Empleado"] = request.form.get("id_Empleado")
    return datos


def _mensaje_validacion(exc):
    return "Datos inválidos: " + "; ".join(err["msg"] for err in exc.errors())


@insp_bp.get("/vista")
def vista():
    tipo_filtro = request.args.get("tipo", "TODOS")
    return render_template(
        "inspecciones.html",
        tipos=service.listar_tipos_inspeccion(),
        inspecciones=service.listar_inspecciones(tipo_filtro),
        tipo_filtro=tipo_filtro,
        es_admin=_es_admin(),
    )


@insp_bp.route("/registrar", methods=["GET", "POST"])
def registrar():
    if request.method == "POST":
        try:
            service.crear_inspeccion(InspeccionCreate(**_leer_formulario(incluir_ids=True)))
            flash("Inspección registrada correctamente.", "success")
            return redirect(url_for("insp_bp.vista"))
        except ValidationError as exc:
            flash(_mensaje_validacion(exc), "warning")
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template(
        "registrar_inspeccion.html",
        contratos=service.listar_contratos(),
        tipos=service.listar_tipos_inspeccion(),
        empleados=service.listar_empleados(),
    )


@insp_bp.route("/<int:id_inspeccion>/editar", methods=["GET", "POST"])
def editar(id_inspeccion):
    if not _es_admin():
        flash("Acceso denegado: solo un Administrador puede editar inspecciones.", "danger")
        return redirect(url_for("insp_bp.vista"))

    inspeccion = service.obtener_inspeccion_por_id(id_inspeccion)
    if not inspeccion:
        flash("La inspección solicitada no existe.", "warning")
        return redirect(url_for("insp_bp.vista"))

    if request.method == "POST":
        try:
            service.actualizar_inspeccion(inspeccion, InspeccionUpdate(**_leer_formulario()))
            flash("Inspección actualizada correctamente.", "success")
            return redirect(url_for("insp_bp.vista"))
        except ValidationError as exc:
            flash(_mensaje_validacion(exc), "warning")
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("editar_inspeccion.html", inspeccion=inspeccion, tipos=service.listar_tipos_inspeccion())


@insp_bp.post("/<int:id_inspeccion>/eliminar")
def eliminar(id_inspeccion):
    if not _es_admin():
        flash("Acceso denegado: solo un Administrador puede eliminar inspecciones.", "danger")
        return redirect(url_for("insp_bp.vista"))

    if service.eliminar_inspeccion(id_inspeccion):
        flash("Inspección eliminada correctamente.", "success")
    else:
        flash("La inspección no existía o ya fue eliminada.", "warning")
    return redirect(url_for("insp_bp.vista"))
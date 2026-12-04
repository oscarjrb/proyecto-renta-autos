from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from pydantic import ValidationError
from app.features.modulo5 import service
from app.features.modulo5.schemas import InspeccionCreate, InspeccionUpdate

insp_bp = Blueprint(
    "insp_bp",
    __name__,
    url_prefix="/inspecciones",
    template_folder="templates",
    static_folder="static",
)


def _es_admin() -> bool:
    """
    Valida si el usuario actual tiene rol de Administrador.
    Ajusta las llaves si tu sesión guarda otro nombre (ej. 'rol', 'nombre_Rol' o 'id_Rol').
    """
    rol = (
        session.get("rol")
        or session.get("nombre_Rol")
        or session.get("tipo_usuario")
        or ""
    )
    return str(rol).strip().lower() in {"administrador", "admin"}


def _inspecciones_filtradas(tipo_filtro: str):
    registros = service.listar_inspecciones()
    if not tipo_filtro or tipo_filtro == "TODOS":
        return registros
    return [
        item for item in registros
        if str(item.get("nombre_Tipo_Inspeccion", "")).strip().lower() == tipo_filtro.strip().lower()
    ]


# ---------------------------------------------------------------------------
# 1. PANEL PRINCIPAL: /inspecciones/vista
# ---------------------------------------------------------------------------
@insp_bp.get("/vista")
def vista():
    tipo_filtro = request.args.get("tipo", "TODOS")
    catalogos = service.listar_catalogos_inspeccion()
    inspecciones = _inspecciones_filtradas(tipo_filtro)

    return render_template(
        "inspecciones.html",
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
        inspecciones=inspecciones,
        tipo_filtro=tipo_filtro,
        es_admin=_es_admin(),
    )


# ---------------------------------------------------------------------------
# 2. VISTA APARTE PARA REGISTRAR: /inspecciones/registrar
# ---------------------------------------------------------------------------
@insp_bp.route("/registrar", methods=["GET", "POST"])
def registrar():
    if request.method == "POST":
        observaciones_raw = (request.form.get("observaciones") or "").strip()
        payload = {
            "id_Contrato": request.form.get("id_Contrato"),
            "id_Empleado": request.form.get("id_Empleado"),
            "id_Tipo_Inspeccion": request.form.get("id_Tipo_Inspeccion"),
            "kilometraje": request.form.get("kilometraje"),
            "nivel_Combustible": request.form.get("nivel_Combustible"),
            "observaciones": observaciones_raw if observaciones_raw else None,
        }

        try:
            datos_validados = InspeccionCreate(**payload)
            service.crear_inspeccion(datos_validados)
            flash("Inspección registrada correctamente.", "success")
            return redirect(url_for("insp_bp.vista"))
        except ValidationError as exc:
            errores = "; ".join(err["msg"] for err in exc.errors())
            flash(f"Datos inválidos: {errores}", "warning")
        except ValueError as exc:
            flash(str(exc), "danger")
        except Exception as exc:
            flash(f"Error inesperado al registrar: {exc}", "danger")

    catalogos = service.listar_catalogos_inspeccion()
    return render_template(
        "registrar_inspeccion.html",
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
    )


# ---------------------------------------------------------------------------
# 3. VISTA APARTE PARA EDITAR (SOLO ADMINISTRADOR): /inspecciones/<id>/editar
# ---------------------------------------------------------------------------
@insp_bp.route("/<int:id_inspeccion>/editar", methods=["GET", "POST"])
def editar(id_inspeccion: int):
    if not _es_admin():
        flash("Acceso denegado: solo un Administrador puede editar inspecciones.", "danger")
        return redirect(url_for("insp_bp.vista"))

    inspeccion = service.obtener_inspeccion_por_id(id_inspeccion)
    if not inspeccion:
        flash("La inspección solicitada no existe.", "warning")
        return redirect(url_for("insp_bp.vista"))

    if request.method == "POST":
        observaciones_raw = (request.form.get("observaciones") or "").strip()
        payload = {
            "id_Tipo_Inspeccion": request.form.get("id_Tipo_Inspeccion"),
            "kilometraje": request.form.get("kilometraje"),
            "nivel_Combustible": request.form.get("nivel_Combustible"),
            "observaciones": observaciones_raw if observaciones_raw else None,
        }

        try:
            datos_actualizados = InspeccionUpdate(**payload)
            service.actualizar_inspeccion(id_inspeccion, datos_actualizados)
            flash("Inspección actualizada correctamente.", "success")
            return redirect(url_for("insp_bp.vista"))
        except ValidationError as exc:
            errores = "; ".join(err["msg"] for err in exc.errors())
            flash(f"Datos inválidos: {errores}", "warning")
        except ValueError as exc:
            flash(str(exc), "danger")
        except Exception as exc:
            flash(f"Error inesperado al actualizar: {exc}", "danger")

    catalogos = service.listar_catalogos_inspeccion()
    return render_template(
        "editar_inspeccion.html",
        inspeccion=inspeccion,
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
    )


# ---------------------------------------------------------------------------
# 4. ELIMINAR INSPECCIÓN (SOLO ADMINISTRADOR): /inspecciones/<id>/eliminar
# ---------------------------------------------------------------------------
@insp_bp.post("/<int:id_inspeccion>/eliminar")
def eliminar(id_inspeccion: int):
    if not _es_admin():
        flash("Acceso denegado: solo un Administrador puede eliminar inspecciones.", "danger")
        return redirect(url_for("insp_bp.vista"))

    try:
        eliminado = service.eliminar_inspeccion(id_inspeccion)
        if eliminado:
            flash("Inspección eliminada correctamente.", "success")
        else:
            flash("La inspección no existía o ya fue eliminada.", "warning")
    except Exception as exc:
        flash(f"No se pudo eliminar la inspección: {exc}", "danger")

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from pydantic import ValidationError
from app.features.modulo5 import service
from app.features.modulo5.schemas import CrearInspeccion, ActualizarInspeccion

insp_bp = Blueprint(
    "insp_bp",
    __name__,
    url_prefix="/inspecciones",
    template_folder="templates",
)

ROLES_GESTION_INSPECCION = {"administrador", "gerente"}


def _es_administrador() -> bool:
    rol = (
        session.get("rol")
        or session.get("nombre_Rol")
        or session.get("tipo_usuario")
        or ""
    )
    return str(rol).strip().lower() in ROLES_GESTION_INSPECCION


def _inspecciones_filtradas(tipo_filtro: str):
    registros = service.listar_inspecciones()
    if not tipo_filtro or tipo_filtro == "TODOS":
        return registros
    return [
        registro
        for registro in registros
        if str(registro.get("nombre_Tipo_Inspeccion", "")).strip().lower()
        == tipo_filtro.strip().lower()
    ]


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
        es_administrador=_es_administrador(),
    )


@insp_bp.route("/registrar", methods=["GET", "POST"])
def registrar():
    if request.method == "POST":
        observaciones_texto = (request.form.get("observaciones") or "").strip()
        marcas_raw = (request.form.get("marcas_danos") or "[]").strip()
        datos_formulario = {
            "id_Contrato": request.form.get("id_Contrato"),
            "id_Empleado": request.form.get("id_Empleado"),
            "id_Tipo_Inspeccion": request.form.get("id_Tipo_Inspeccion"),
            "kilometraje": request.form.get("kilometraje"),
            "nivel_Combustible": request.form.get("nivel_Combustible"),
            "observaciones": observaciones_texto if observaciones_texto else None,
            "marcas_danos": marcas_raw if marcas_raw else "[]",
        }

        try:
            datos_validados = CrearInspeccion(**datos_formulario)
            service.crear_inspeccion(datos_validados)
            flash("Inspección registrada correctamente.", "success")
            return redirect(url_for("insp_bp.vista"))
        except ValidationError as error:
            errores = "; ".join(detalle["msg"] for detalle in error.errors())
            flash(f"Datos inválidos: {errores}", "warning")
        except ValueError as error:
            flash(str(error), "danger")
        except Exception as error:
            flash(f"Error inesperado al registrar: {error}", "danger")

    catalogos = service.listar_catalogos_inspeccion()
    return render_template(
        "registrar_inspeccion.html",
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
    )


@insp_bp.route("/<int:id_inspeccion>/editar", methods=["GET", "POST"])
def editar(id_inspeccion: int):
    if not _es_administrador():
        flash(
            "Acceso denegado: solo un Administrador o Gerente puede editar inspecciones.",
            "danger",
        )
        return redirect(url_for("insp_bp.vista"))

    inspeccion = service.obtener_inspeccion_por_id(id_inspeccion)
    if not inspeccion:
        flash("La inspección solicitada no existe.", "warning")
        return redirect(url_for("insp_bp.vista"))

    if request.method == "POST":
        observaciones_texto = (request.form.get("observaciones") or "").strip()
        marcas_raw = (request.form.get("marcas_danos") or "[]").strip()
        datos_formulario = {
            "id_Tipo_Inspeccion": request.form.get("id_Tipo_Inspeccion"),
            "kilometraje": request.form.get("kilometraje"),
            "nivel_Combustible": request.form.get("nivel_Combustible"),
            "observaciones": observaciones_texto if observaciones_texto else None,
            "marcas_danos": marcas_raw if marcas_raw else "[]",
        }

        try:
            datos_actualizados = ActualizarInspeccion(**datos_formulario)
            service.actualizar_inspeccion(id_inspeccion, datos_actualizados)
            flash("Inspección actualizada correctamente.", "success")
            return redirect(url_for("insp_bp.vista"))
        except ValidationError as error:
            errores = "; ".join(detalle["msg"] for detalle in error.errors())
            flash(f"Datos inválidos: {errores}", "warning")
        except ValueError as error:
            flash(str(error), "danger")
        except Exception as error:
            flash(f"Error inesperado al actualizar: {error}", "danger")

    catalogos = service.listar_catalogos_inspeccion()
    return render_template(
        "editar_inspeccion.html",
        inspeccion=inspeccion,
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
    )


@insp_bp.post("/<int:id_inspeccion>/eliminar")
def eliminar(id_inspeccion: int):
    if not _es_administrador():
        flash(
            "Acceso denegado: solo un Administrador o Gerente puede eliminar inspecciones.",
            "danger",
        )
        return redirect(url_for("insp_bp.vista"))

    try:
        eliminado = service.eliminar_inspeccion(id_inspeccion)
        if eliminado:
            flash("Inspección eliminada correctamente.", "success")
        else:
            flash("La inspección no existía o ya fue eliminada.", "warning")
    except Exception as error:
        flash(f"No se pudo eliminar la inspección: {error}", "danger")

    return redirect(url_for("insp_bp.vista"))
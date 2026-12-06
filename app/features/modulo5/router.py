from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from pydantic import ValidationError
from app.features.modulo5 import service
from app.features.modulo5.schemas import CrearInspeccion, ActualizarInspeccion

insp_bp = Blueprint(
    "insp_bp",
    __name__,
    url_prefix="/inspecciones",
    template_folder="templates",
    static_folder="static",
)

ROLES_ADMIN = {"administrador", "admin", "gerente"}
ROLES_INSPECTOR = {"inspector"}
ROLES_ASESOR = {"asesor"}


def _obtener_rol_actual() -> str:
    """Resuelve el rol por nombre desde sesión o BD (nunca por ID fijo)."""
    rol = (
        session.get("rol")
        or session.get("nombre_Rol")
        or session.get("nombre_rol")
        or session.get("tipo_usuario")
        or ""
    )
    rol_limpio = str(rol).strip().lower()
    if rol_limpio:
        return rol_limpio

    id_usuario = session.get("id_Usuario") or session.get("id_usuario") or session.get("user_id")
    correo = session.get("correo") or session.get("email") or session.get("correo_Acceso")
    return service.obtener_rol_usuario_bd(id_usuario=id_usuario, correo=correo)


def _es_administrador() -> bool:
    return _obtener_rol_actual() in ROLES_ADMIN


def _es_inspector() -> bool:
    return _obtener_rol_actual() in ROLES_INSPECTOR


def _es_asesor() -> bool:
    return _obtener_rol_actual() in ROLES_ASESOR


def _puede_ver_inspecciones() -> bool:
    return _es_administrador() or _es_inspector() or _es_asesor()


def _puede_registrar_inspecciones() -> bool:
    return _es_administrador() or _es_inspector()


def _obtener_empleado_actual():
    nombre_sesion = (
        session.get("nombre")
        or session.get("nombre_completo")
        or session.get("nombre_usuario")
        or session.get("usuario")
    )
    return service.obtener_empleado_sesion(
        id_empleado=session.get("id_Empleado") or session.get("id_empleado"),
        id_usuario=session.get("id_Usuario") or session.get("id_usuario") or session.get("user_id"),
        correo=session.get("correo") or session.get("email") or session.get("correo_Acceso"),
        nombre_sesion=nombre_sesion,
    )


def _denegar_acceso(mensaje: str = "Acceso denegado a este módulo."):
    flash(mensaje, "danger")
    return redirect("/")


def _inspecciones_filtradas(tipo_filtro: str, busqueda: str = ""):
    registros = service.listar_inspecciones()
    termino = (busqueda or "").strip().lower()
    termino_contrato = termino.lstrip("#")

    if termino_contrato.startswith("contrato"):
        termino_contrato = termino_contrato.replace("contrato", "", 1).strip().lstrip("#")

    filtrados = []
    for registro in registros:
        if tipo_filtro and tipo_filtro != "TODOS":
            if str(registro.get("nombre_Tipo_Inspeccion", "")).strip().lower() != tipo_filtro.strip().lower():
                continue

        if termino:
            id_contrato = str(registro.get("id_Contrato") or "").strip().lower()
            etiqueta_contrato = f"contrato #{id_contrato}"
            cliente = str(registro.get("nombre_Cliente") or "").lower()
            empleado = str(registro.get("nombre_Empleado") or "").lower()
            tipo_ins = str(registro.get("nombre_Tipo_Inspeccion") or "").lower()
            modelo = str(registro.get("nombre_Modelo") or "").lower()
            observaciones = str(registro.get("observaciones") or "").lower()

            if termino_contrato.isdigit():
                coincide = id_contrato == termino_contrato or termino in etiqueta_contrato
            else:
                coincide = (
                    termino in etiqueta_contrato
                    or termino in cliente
                    or termino in empleado
                    or termino in tipo_ins
                    or termino in modelo
                    or termino in observaciones
                )

            if not coincide:
                continue

        filtrados.append(registro)

    return filtrados


@insp_bp.get("/vista")
def vista():
    if not _puede_ver_inspecciones():
        return _denegar_acceso(
            "Acceso denegado: este módulo es exclusivo para Administradores, Gerentes, Inspectores y Asesores."
        )

    tipo_filtro = request.args.get("tipo", "TODOS")
    busqueda = (request.args.get("q") or "").strip()
    catalogos = service.listar_catalogos_inspeccion(solo_inspectores=True)
    inspecciones = _inspecciones_filtradas(tipo_filtro, busqueda=busqueda)

    es_admin = _es_administrador()
    puede_registrar = _puede_registrar_inspecciones()

    return render_template(
        "inspecciones.html",
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
        inspecciones=inspecciones,
        tipo_filtro=tipo_filtro,
        busqueda=busqueda,
        es_administrador=es_admin,
        es_admin=es_admin,
        puede_registrar=puede_registrar,
        es_asesor=_es_asesor(),
        inspector_actual=_obtener_empleado_actual(),
    )


@insp_bp.get("/<int:id_inspeccion>/ver")
def ver(id_inspeccion: int):
    if not _puede_ver_inspecciones():
        return _denegar_acceso("Acceso denegado para consultar inspecciones.")

    inspeccion = service.obtener_inspeccion_por_id(id_inspeccion)
    if not inspeccion:
        flash("La inspección solicitada no existe.", "warning")
        return redirect(url_for("insp_bp.vista"))

    return render_template(
        "ver_inspeccion.html",
        inspeccion=inspeccion,
        es_administrador=_es_administrador(),
        es_asesor=_es_asesor(),
    )


@insp_bp.route("/registrar", methods=["GET", "POST"])
def registrar():
    if not _puede_registrar_inspecciones():
        flash(
            "Acceso denegado: tu rol solo permite consultar inspecciones.",
            "danger",
        )
        return redirect(url_for("insp_bp.vista"))

    es_admin = _es_administrador()
    es_insp = _es_inspector()
    inspector_actual = _obtener_empleado_actual()

    if request.method == "POST":
        observaciones_texto = (request.form.get("observaciones") or "").strip()
        marcas_raw = (request.form.get("marcas_danos") or "[]").strip()

        if es_insp and not es_admin:
            if not inspector_actual or not inspector_actual.get("id_Empleado"):
                flash(
                    "No se pudo identificar tu usuario como inspector en la sesión.",
                    "danger",
                )
                return redirect(url_for("insp_bp.registrar"))
            id_empleado_asignado = inspector_actual["id_Empleado"]
        else:
            id_empleado_asignado = request.form.get("id_Empleado") or (
                inspector_actual["id_Empleado"] if (inspector_actual and inspector_actual.get("id_Empleado")) else None
            )

        datos_formulario = {
            "id_Contrato": request.form.get("id_Contrato"),
            "id_Empleado": id_empleado_asignado,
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

    catalogos = service.listar_catalogos_inspeccion(solo_inspectores=True)
    return render_template(
        "registrar_inspeccion.html",
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
        inspector_actual=inspector_actual,
        puede_elegir_empleado=es_admin or not es_insp,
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

    catalogos = service.listar_catalogos_inspeccion(solo_inspectores=True)
    return render_template(
        "editar_inspeccion.html",
        inspeccion=inspeccion,
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
        inspector_actual=_obtener_empleado_actual(),
        puede_elegir_empleado=False,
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
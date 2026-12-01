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
ROLES_INSPECTOR = {"inspector"}
ROLES_PERMITIDOS_INSPECCION = ROLES_GESTION_INSPECCION | ROLES_INSPECTOR


def _obtener_rol_sesion() -> str:
    rol = (
        session.get("rol")
        or session.get("nombre_Rol")
        or session.get("tipo_usuario")
        or ""
    )
    return str(rol).strip().lower()


def _obtener_empleado_actual():
    return service.obtener_empleado_sesion(
        id_empleado=session.get("id_Empleado") or session.get("id_empleado"),
        id_usuario=session.get("id_Usuario") or session.get("id_usuario") or session.get("user_id"),
        correo=session.get("correo") or session.get("email"),
    )


def _es_administrador() -> bool:
    rol = _obtener_rol_sesion()
    if rol in ROLES_GESTION_INSPECCION:
        return True
    emp = _obtener_empleado_actual()
    correo = str((emp or {}).get("correo") or "").strip().lower()
    return correo.startswith("admin") or correo.startswith("gerencia")


def _es_inspector() -> bool:
    rol = _obtener_rol_sesion()
    if rol in ROLES_INSPECTOR:
        return True
    emp = _obtener_empleado_actual()
    correo = str((emp or {}).get("correo") or "").strip().lower()
    return correo.startswith("inspector")


def _tiene_acceso_inspecciones() -> bool:
    rol = _obtener_rol_sesion()
    if rol == "asesor":
        return False
    return _es_administrador() or _es_inspector()


def _denegar_acceso():
    flash(
        "Acceso denegado: este módulo es exclusivo para Inspectores, Administradores y Gerentes.",
        "danger",
    )
    return redirect("/")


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
    if not _tiene_acceso_inspecciones():
        return _denegar_acceso()

    tipo_filtro = request.args.get("tipo", "TODOS")
    catalogos = service.listar_catalogos_inspeccion(solo_inspectores=True)
    inspecciones = _inspecciones_filtradas(tipo_filtro)

    return render_template(
        "inspecciones.html",
        contratos=catalogos["contratos"],
        tipos=catalogos["tipos_inspeccion"],
        empleados=catalogos["empleados"],
        inspecciones=inspecciones,
        tipo_filtro=tipo_filtro,
        es_administrador=_es_administrador(),
        inspector_actual=_obtener_empleado_actual(),
    )


@insp_bp.route("/registrar", methods=["GET", "POST"])
def registrar():
    if not _tiene_acceso_inspecciones():
        return _denegar_acceso()

    es_admin = _es_administrador()
    es_insp = _es_inspector()
    inspector_actual = _obtener_empleado_actual()

    if request.method == "POST":
        observaciones_texto = (request.form.get("observaciones") or "").strip()
        marcas_raw = (request.form.get("marcas_danos") or "[]").strip()

        if es_insp and not es_admin:
            if not inspector_actual:
                flash(
                    "No se pudo identificar tu usuario como inspector en la sesión.",
                    "danger",
                )
                return redirect(url_for("insp_bp.registrar"))
            id_empleado_asignado = inspector_actual["id_Empleado"]
        else:
            id_empleado_asignado = request.form.get("id_Empleado") or (
                inspector_actual["id_Empleado"] if inspector_actual else None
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

# =========================================================================
# [TEMPORAL - SOLO PRUEBA: BORRAR ESTE BLOQUE AL TERMINAR DE PROBAR]
# =========================================================================
from werkzeug.security import check_password_hash
from app.core.database import get_connection


def _verificar_clave_prueba(guardada: str, ingresada: str) -> bool:
    if not guardada or not ingresada:
        return False
    if guardada.startswith(("scrypt:", "pbkdf2:", "argon2:")):
        try:
            return check_password_hash(guardada, ingresada)
        except Exception:
            return False
    return guardada == ingresada


@insp_bp.route("/test-login", methods=["GET", "POST"])
def test_login():
    if request.method == "POST":
        correo = (request.form.get("correo") or "").strip()
        contrasena = request.form.get("contrasena") or ""

        conexion = get_connection()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        u.id_Usuario,
                        u.correo_Acceso,
                        u.contrasena_Hash,
                        u.id_Estado_Usuario,
                        r.nombre_Rol,
                        e.id_Empleado
                    FROM Usuarios u
                    LEFT JOIN Roles r ON u.id_Rol = r.id_Rol
                    LEFT JOIN Empleados e ON e.id_Usuario = u.id_Usuario
                    WHERE LOWER(u.correo_Acceso) = LOWER(%s)
                    LIMIT 1
                    """,
                    (correo,),
                )
                fila = cursor.fetchone()
        finally:
            conexion.close()

        if not fila:
            flash("Usuario no encontrado.", "danger")
            return render_template("login_prueba.html")

        if isinstance(fila, dict):
            id_usuario = fila.get("id_Usuario")
            correo_acceso = fila.get("correo_Acceso")
            clave_bd = fila.get("contrasena_Hash")
            estado_usuario = fila.get("id_Estado_Usuario")
            nombre_rol = fila.get("nombre_Rol")
            id_empleado = fila.get("id_Empleado")
        else:
            id_usuario, correo_acceso, clave_bd, estado_usuario, nombre_rol, id_empleado = fila

        if estado_usuario is not None and int(estado_usuario) != 1:
            flash("El usuario no está activo.", "warning")
            return render_template("login_prueba.html")

        if not _verificar_clave_prueba(str(clave_bd or ""), contrasena):
            flash("Contraseña incorrecta.", "danger")
            return render_template("login_prueba.html")

        session.clear()
        session["id_Usuario"] = id_usuario
        session["id_Empleado"] = id_empleado
        session["correo"] = correo_acceso
        session["rol"] = nombre_rol or ""

        flash(f"Sesión iniciada como {correo_acceso}.", "success")
        return redirect(url_for("insp_bp.vista"))

    return render_template("login_prueba.html")


@insp_bp.get("/test-logout")
def test_logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("insp_bp.test_login"))
# =========================================================================
# [FIN TEMPORAL - SOLO PRUEBA: BORRAR HASTA AQUI]
# =========================================================================
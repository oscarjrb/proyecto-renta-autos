from datetime import date
from flask import Blueprint, flash, render_template, request
from app.core.sesion import GERENTE, requiere_rol
from .service import generar_reporte

rpt_bp = Blueprint("reportes", __name__, url_prefix="/reportes", template_folder="templates", static_folder="static")


@rpt_bp.before_request
def revisar_permisos():
    return requiere_rol(GERENTE)


@rpt_bp.get("/")
def vista_reportes():
    # Por defecto se muestra el mes actual
    hoy = date.today()
    desde, hasta = hoy.replace(day=1), hoy
    categoria = (request.args.get("categoria") or "Todas").strip()
    try:
        if request.args.get("desde"):
            desde = date.fromisoformat(request.args["desde"])
        if request.args.get("hasta"):
            hasta = date.fromisoformat(request.args["hasta"])
        if hasta < desde:
            raise ValueError("la fecha 'Hasta' no puede ser anterior a 'Desde'")
    except ValueError as exc:
        flash(f"Filtros inválidos ({exc}). Se muestran los datos del mes actual.", "warning")
        desde, hasta = hoy.replace(day=1), hoy

    return render_template("reportes.html", reporte=generar_reporte(desde, hasta, categoria))
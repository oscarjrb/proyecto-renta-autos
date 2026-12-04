from datetime import date
from flask import Blueprint, render_template, request
from .schemas import ReporteFiltros
from .service import generar_reporte

rpt_bp = Blueprint(
    "reportes",
    __name__,
    url_prefix="/reportes",
    template_folder="templates",
    static_folder="static",
)

@rpt_bp.get("/")
@rpt_bp.get("/dashboard")
@rpt_bp.get("/vista")
def vista_reportes():
    hoy = date.today()
    desde = request.args.get("desde") or hoy.replace(day=1).isoformat()
    hasta = request.args.get("hasta") or hoy.isoformat()
    categoria = request.args.get("categoria") or "Todas"

    filtros = ReporteFiltros(
        fecha_inicio=date.fromisoformat(desde),
        fecha_fin=date.fromisoformat(hasta),
        categoria=categoria,
    )
    reporte = generar_reporte(filtros.fecha_inicio, filtros.fecha_fin, filtros.categoria)
    return render_template("reportes.html", reporte=reporte)
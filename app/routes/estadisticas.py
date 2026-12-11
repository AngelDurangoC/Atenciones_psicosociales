from flask import Blueprint, render_template, request

from ..auth import coordinador_required
from ..models.estadisticas import (
    atenciones_por_coordinacion,
    atenciones_por_mes,
    atenciones_por_programa,
    atenciones_por_profesional,
    atenciones_por_tipo,
    resumen_general,
)
from ..models.usuarios import listar_usuarios


bp = Blueprint("estadisticas", __name__)


@bp.route("/")
@coordinador_required
def index():
    profesional_id = request.args.get("profesional", type=int)
    coordinacion = request.args.get("coordinacion")
    desde = request.args.get("desde")
    hasta = request.args.get("hasta")
    return render_template(
        "estadisticas/index.html",
        resumen=resumen_general(),
        por_tipo=atenciones_por_tipo(profesional_id, coordinacion, desde, hasta),
        por_mes=atenciones_por_mes(profesional_id, coordinacion, desde, hasta),
        por_profesional=atenciones_por_profesional(profesional_id, coordinacion, desde, hasta),
        por_coordinacion=atenciones_por_coordinacion(profesional_id, coordinacion, desde, hasta),
        por_programa=atenciones_por_programa(profesional_id, coordinacion, desde, hasta),
        profesionales=listar_usuarios("profesional"),
    )
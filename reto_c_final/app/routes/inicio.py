from flask import Blueprint, redirect, session, url_for

from ..auth import login_required


bp = Blueprint("inicio", __name__)


@bp.route("/inicio")
@login_required
def index():
    rutas_por_rol = {
        "aprendiz": "atenciones.mis_solicitudes",
        "profesional": "aprendices.lista",
        "coordinador": "estadisticas.index",
        "administrador": "admin.usuarios",
    }
    return redirect(url_for(rutas_por_rol[session["usuario_rol"]]))
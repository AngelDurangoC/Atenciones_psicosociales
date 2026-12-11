from flask import Blueprint, render_template

from ..auth import login_required
from ..models.estadisticas import resumen_general


bp = Blueprint("inicio", __name__)


@bp.route("/")
@login_required
def index():
    return render_template("inicio/index.html", resumen=resumen_general())


@bp.route("/inicio")
@login_required
def inicio():
    return index()
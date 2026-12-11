from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..auth import admin_required, profesional_required
from ..models.aprendices import listar_aprendices, obtener_aprendiz
from ..services.historial import historial_aprendiz


bp = Blueprint("aprendices", __name__)


@bp.route("/")
@profesional_required
def lista():
    aprendices = listar_aprendices(request.args.get("q"))
    return render_template("aprendices/lista.html", aprendices=aprendices)


@bp.route("/nuevo", methods=["GET", "POST"])
@admin_required
def nuevo():
    return redirect(url_for("admin.nuevo_usuario"))


@bp.route("/<int:aprendiz_id>")
@profesional_required
def detalle(aprendiz_id):
    aprendiz = obtener_aprendiz(aprendiz_id)
    if aprendiz is None:
        flash("Aprendiz no encontrado.", "warning")
        return redirect(url_for("aprendices.lista"))
    historial = historial_aprendiz(aprendiz_id)
    from ..models.solicitudes import listar_solicitudes
    return render_template(
        "aprendices/detalle.html",
        aprendiz=aprendiz,
        atenciones=historial["atenciones"],
        seguimientos=historial["seguimientos"],
        cronologia=historial["cronologia"],
        solicitudes=listar_solicitudes(aprendiz_id),
    )


@bp.route("/<int:aprendiz_id>/editar", methods=["GET", "POST"])
@admin_required
def editar(aprendiz_id):
    aprendiz = obtener_aprendiz(aprendiz_id)
    if aprendiz is None:
        flash("Aprendiz no encontrado.", "warning")
        return redirect(url_for("aprendices.lista"))
    if aprendiz["usuario_id"] is None:
        flash("Este perfil aún no está vinculado a un usuario.", "warning")
        return redirect(url_for("admin.usuarios"))
    return redirect(url_for("admin.editar_usuario", usuario_id=aprendiz["usuario_id"]))
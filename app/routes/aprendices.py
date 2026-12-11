from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..auth import login_required
from ..auditoria import registrar_accion
from ..models.aprendices import (
    actualizar_aprendiz,
    crear_aprendiz,
    listar_aprendices,
    obtener_aprendiz,
)
from ..services.historial import historial_aprendiz


bp = Blueprint("aprendices", __name__)


@bp.route("/")
@login_required
def lista():
    aprendices = listar_aprendices(request.args.get("q"))
    return render_template("aprendices/lista.html", aprendices=aprendices)


@bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():
    if request.method == "POST":
        try:
            aprendiz_id = crear_aprendiz(request.form.to_dict())
            registrar_accion("crear", "aprendiz", aprendiz_id)
            flash("Aprendiz registrado correctamente.", "success")
            return redirect(url_for("aprendices.lista"))
        except Exception:
            flash("No fue posible registrar el aprendiz. Verifica el documento.", "danger")
    return render_template("aprendices/formulario.html", aprendiz=None)


@bp.route("/<int:aprendiz_id>")
@login_required
def detalle(aprendiz_id):
    aprendiz = obtener_aprendiz(aprendiz_id)
    if aprendiz is None:
        flash("Aprendiz no encontrado.", "warning")
        return redirect(url_for("aprendices.lista"))
    historial = historial_aprendiz(aprendiz_id)
    return render_template(
        "aprendices/detalle.html",
        aprendiz=aprendiz,
        atenciones=historial["atenciones"],
        seguimientos=historial["seguimientos"],
    )


@bp.route("/<int:aprendiz_id>/editar", methods=["GET", "POST"])
@login_required
def editar(aprendiz_id):
    aprendiz = obtener_aprendiz(aprendiz_id)
    if aprendiz is None:
        flash("Aprendiz no encontrado.", "warning")
        return redirect(url_for("aprendices.lista"))
    if request.method == "POST":
        try:
            actualizar_aprendiz(aprendiz_id, request.form.to_dict())
            registrar_accion("editar", "aprendiz", aprendiz_id)
            flash("Aprendiz actualizado correctamente.", "success")
            return redirect(url_for("aprendices.detalle", aprendiz_id=aprendiz_id))
        except Exception:
            flash("No fue posible actualizar el aprendiz.", "danger")
    return render_template("aprendices/formulario.html", aprendiz=aprendiz)
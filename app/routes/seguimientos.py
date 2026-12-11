from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..auth import login_required
from ..auditoria import registrar_accion
from ..models.atenciones import listar_atenciones
from ..models.seguimientos import (
    actualizar_seguimiento,
    crear_seguimiento,
    listar_seguimientos,
    obtener_seguimiento,
)


bp = Blueprint("seguimientos", __name__)


@bp.route("/")
@login_required
def lista():
    return render_template("seguimientos/lista.html", seguimientos=listar_seguimientos())


@bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():
    if request.method == "POST":
        datos = request.form.to_dict()
        datos["responsable_id"] = session.get("usuario_id")
        try:
            seguimiento_id = crear_seguimiento(datos)
            registrar_accion("crear", "seguimiento", seguimiento_id)
            flash("Seguimiento registrado correctamente.", "success")
            return redirect(url_for("seguimientos.lista"))
        except Exception:
            flash("No fue posible registrar el seguimiento.", "danger")
    return render_template(
        "seguimientos/formulario.html",
        seguimiento=None,
        atenciones=listar_atenciones(),
    )


@bp.route("/<int:seguimiento_id>")
@login_required
def detalle(seguimiento_id):
    seguimiento = obtener_seguimiento(seguimiento_id)
    if seguimiento is None:
        flash("Seguimiento no encontrado.", "warning")
        return redirect(url_for("seguimientos.lista"))
    return render_template("seguimientos/detalle.html", seguimiento=seguimiento)


@bp.route("/<int:seguimiento_id>/editar", methods=["GET", "POST"])
@login_required
def editar(seguimiento_id):
    seguimiento = obtener_seguimiento(seguimiento_id)
    if seguimiento is None:
        flash("Seguimiento no encontrado.", "warning")
        return redirect(url_for("seguimientos.lista"))
    if request.method == "POST":
        actualizar_seguimiento(seguimiento_id, request.form.to_dict())
        registrar_accion("editar", "seguimiento", seguimiento_id)
        flash("Seguimiento actualizado correctamente.", "success")
        return redirect(url_for("seguimientos.detalle", seguimiento_id=seguimiento_id))
    return render_template(
        "seguimientos/formulario.html",
        seguimiento=seguimiento,
        atenciones=listar_atenciones(),
    )
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..auth import profesional_required
from ..auditoria import registrar_accion
from ..models.atenciones import listar_atenciones, obtener_atencion
from ..models.seguimientos import (
    crear_seguimiento,
    listar_seguimientos,
    obtener_seguimiento,
)


bp = Blueprint("seguimientos", __name__)


def _registrar(datos, destino):
    datos["responsable_id"] = session["usuario_id"]
    try:
        seguimiento_id = crear_seguimiento(datos)
        registrar_accion(
            "registrar_seguimiento",
            "seguimiento",
            seguimiento_id,
            f"Seguimiento #{seguimiento_id} asociado a la atención #{datos['atencion_id']}.",
        )
        flash("Seguimiento registrado correctamente.", "success")
        return redirect(destino)
    except (KeyError, ValueError):
        flash("No fue posible registrar el seguimiento. Verifica los datos.", "danger")
        return None


@bp.route("/")
@profesional_required
def lista():
    return render_template("seguimientos/lista.html", seguimientos=listar_seguimientos())


@bp.route("/nuevo", methods=["GET", "POST"])
@profesional_required
def nuevo():
    if request.method == "POST":
        datos = request.form.to_dict()
        response = _registrar(datos, url_for("seguimientos.lista"))
        if response is not None:
            return response
    return render_template(
        "seguimientos/formulario.html",
        seguimiento=None,
        atenciones=listar_atenciones(),
    )


@bp.route("/atencion/<int:atencion_id>/nuevo", methods=["GET", "POST"])
@profesional_required
def nuevo_por_atencion(atencion_id):
    atencion = obtener_atencion(atencion_id)
    if atencion is None:
        flash("Atención no encontrada.", "warning")
        return redirect(url_for("atenciones.lista"))
    if request.method == "POST":
        datos = request.form.to_dict()
        datos["atencion_id"] = atencion_id
        response = _registrar(datos, url_for("atenciones.detalle", atencion_id=atencion_id))
        if response is not None:
            return response
    return render_template(
        "seguimientos/formulario.html",
        seguimiento=None,
        atenciones=[atencion],
        atencion_fija=atencion,
    )


@bp.route("/<int:seguimiento_id>")
@profesional_required
def detalle(seguimiento_id):
    seguimiento = obtener_seguimiento(seguimiento_id)
    if seguimiento is None:
        flash("Seguimiento no encontrado.", "warning")
        return redirect(url_for("seguimientos.lista"))
    return render_template("seguimientos/detalle.html", seguimiento=seguimiento)
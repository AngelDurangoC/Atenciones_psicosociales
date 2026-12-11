from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..auth import login_required
from ..auditoria import registrar_accion
from ..models.aprendices import listar_aprendices
from ..models.atenciones import (
    actualizar_atencion,
    crear_atencion,
    listar_atenciones,
    obtener_atencion,
)


bp = Blueprint("atenciones", __name__)


@bp.route("/")
@login_required
def lista():
    atenciones = listar_atenciones(
        request.args.get("profesional", type=int),
        request.args.get("coordinacion"),
        request.args.get("desde"),
        request.args.get("hasta"),
    )
    from ..models.usuarios import listar_usuarios
    return render_template(
        "atenciones/lista.html",
        atenciones=atenciones,
        profesionales=listar_usuarios(),
    )


@bp.route("/nueva", methods=["GET", "POST"])
@login_required
def nueva():
    if request.method == "POST":
        datos = request.form.to_dict()
        datos["usuario_id"] = session.get("usuario_id")
        try:
            atencion_id = crear_atencion(datos)
            registrar_accion("crear", "atencion", atencion_id)
            flash("Atención registrada correctamente.", "success")
            return redirect(url_for("atenciones.lista"))
        except Exception:
            flash("No fue posible registrar la atención.", "danger")
    return render_template(
        "atenciones/formulario.html",
        atencion=None,
        aprendices=listar_aprendices(),
    )


@bp.route("/<int:atencion_id>")
@login_required
def detalle(atencion_id):
    atencion = obtener_atencion(atencion_id)
    if atencion is None:
        flash("Atención no encontrada.", "warning")
        return redirect(url_for("atenciones.lista"))
    return render_template("atenciones/detalle.html", atencion=atencion)


@bp.route("/<int:atencion_id>/editar", methods=["GET", "POST"])
@login_required
def editar(atencion_id):
    atencion = obtener_atencion(atencion_id)
    if atencion is None:
        flash("Atención no encontrada.", "warning")
        return redirect(url_for("atenciones.lista"))
    if request.method == "POST":
        actualizar_atencion(atencion_id, request.form.to_dict())
        registrar_accion("editar", "atencion", atencion_id)
        flash("Atención actualizada correctamente.", "success")
        return redirect(url_for("atenciones.detalle", atencion_id=atencion_id))
    return render_template(
        "atenciones/formulario.html",
        atencion=atencion,
        aprendices=listar_aprendices(),
    )
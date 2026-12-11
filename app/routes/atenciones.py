import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..auth import aprendiz_required, profesional_required
from ..auditoria import registrar_accion
from ..models.atenciones import (
    crear_atencion,
    listar_atenciones,
    obtener_atencion,
)
from ..models.solicitudes import crear_solicitud, listar_solicitudes
from ..models.usuarios import obtener_aprendiz_por_usuario
from ..services.historial import historial_aprendiz


bp = Blueprint("atenciones", __name__)


@bp.route("/mis-solicitudes")
@aprendiz_required
def mis_solicitudes():
    aprendiz = obtener_aprendiz_por_usuario(session["usuario_id"])
    if aprendiz is None:
        flash("Tu perfil de aprendiz aún no está vinculado. Contacta al administrador.", "warning")
        return render_template(
            "atenciones/mis_solicitudes.html",
            aprendiz=None,
            solicitudes=[],
            atenciones=[],
            seguimientos=[],
        )
    historial = historial_aprendiz(aprendiz["id"])
    return render_template(
        "atenciones/mis_solicitudes.html",
        aprendiz=aprendiz,
        solicitudes=listar_solicitudes(aprendiz["id"]),
        atenciones=historial["atenciones"],
        seguimientos=historial["seguimientos"],
    )


@bp.route("/solicitar", methods=["GET", "POST"])
@aprendiz_required
def solicitar():
    aprendiz = obtener_aprendiz_por_usuario(session["usuario_id"])
    if aprendiz is None:
        flash("Tu perfil de aprendiz aún no está vinculado. Contacta al administrador.", "warning")
        return redirect(url_for("atenciones.mis_solicitudes"))
    if request.method == "POST":
        try:
            solicitud_id = crear_solicitud(aprendiz["id"], request.form)
            registrar_accion(
                "solicitud_atencion",
                "solicitud_atencion",
                solicitud_id,
                "Solicitud enviada por el aprendiz",
            )
            flash("Tu solicitud fue enviada correctamente.", "success")
            return redirect(url_for("atenciones.mis_solicitudes"))
        except ValueError as error:
            flash(str(error), "danger")
    return render_template("atenciones/solicitud.html")


@bp.route("/")
@profesional_required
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
        profesionales=listar_usuarios("profesional"),
    )


@bp.route("/nueva", methods=["GET", "POST"])
@profesional_required
def nueva():
    if request.method == "POST":
        datos = request.form.to_dict()
        datos["usuario_id"] = session.get("usuario_id")
        try:
            atencion_id = crear_atencion(datos)
            registrar_accion(
                "registrar_atencion",
                "atencion",
                atencion_id,
                f"Atención #{atencion_id} registrada por el profesional autenticado.",
            )
            flash("Atención registrada correctamente.", "success")
            return redirect(url_for("atenciones.lista"))
        except (KeyError, ValueError, sqlite3.IntegrityError):
            flash("No fue posible registrar la atención.", "danger")
    return render_template(
        "atenciones/formulario.html",
        atencion=None,
    )


@bp.route("/<int:atencion_id>")
@profesional_required
def detalle(atencion_id):
    atencion = obtener_atencion(atencion_id)
    if atencion is None:
        flash("Atención no encontrada.", "warning")
        return redirect(url_for("atenciones.lista"))
    from ..models.seguimientos import listar_seguimientos
    return render_template(
        "atenciones/detalle.html",
        atencion=atencion,
        seguimientos=listar_seguimientos(atencion_id),
    )
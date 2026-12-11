from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..auth import admin_required
from ..auditoria import registrar_accion
from ..models.usuarios import (
    actualizar_usuario,
    crear_usuario,
    listar_usuarios,
    obtener_usuario,
)


bp = Blueprint("admin", __name__)


@bp.route("/usuarios")
@admin_required
def usuarios():
    return render_template("admin/usuarios.html", usuarios=listar_usuarios())


@bp.route("/usuarios/nuevo", methods=["GET", "POST"])
@admin_required
def nuevo_usuario():
    if request.method == "POST":
        try:
            usuario_id = crear_usuario(
                request.form.get("nombre"),
                request.form.get("usuario"),
                request.form.get("password"),
                request.form.get("rol", "psicologo"),
                1 if request.form.get("activo") else 0,
                request.form.get("coordinacion"),
            )
            registrar_accion("crear", "usuario", usuario_id)
            flash("Usuario creado correctamente.", "success")
            return redirect(url_for("admin.usuarios"))
        except Exception:
            flash("No fue posible crear el usuario.", "danger")
    return render_template("admin/formulario_usuario.html", usuario=None)


@bp.route("/usuarios/<int:usuario_id>/editar", methods=["GET", "POST"])
@admin_required
def editar_usuario(usuario_id):
    usuario = obtener_usuario(usuario_id)
    if usuario is None:
        flash("Usuario no encontrado.", "warning")
        return redirect(url_for("admin.usuarios"))
    if request.method == "POST":
        try:
            actualizar_usuario(
                usuario_id,
                request.form.get("nombre"),
                request.form.get("usuario"),
                request.form.get("rol"),
                1 if request.form.get("activo") else 0,
                request.form.get("password") or None,
                request.form.get("coordinacion"),
            )
            registrar_accion("editar", "usuario", usuario_id)
            flash("Usuario actualizado correctamente.", "success")
            return redirect(url_for("admin.usuarios"))
        except Exception:
            flash("No fue posible actualizar el usuario.", "danger")
    return render_template("admin/formulario_usuario.html", usuario=usuario)
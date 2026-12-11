import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..auth import admin_required
from ..auditoria import registrar_accion
from ..models.usuarios import (
    actualizar_usuario,
    crear_usuario,
    desactivar_usuario,
    listar_usuarios,
    obtener_aprendiz_por_usuario,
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
            datos = request.form.to_dict()
            datos["activo"] = request.form.get("activo")
            usuario_id = crear_usuario(datos)
            registrar_accion(
                "crear_usuario",
                "usuario",
                usuario_id,
                "Perfil, rol y PIN asignados por el administrador",
            )
            flash("Usuario creado correctamente.", "success")
            return redirect(url_for("admin.usuarios"))
        except ValueError as error:
            flash(str(error), "danger")
        except sqlite3.IntegrityError:
            flash("El usuario, documento o PIN ya está registrado.", "danger")
    return render_template("admin/formulario_usuario.html", usuario=None, aprendiz=None)


@bp.route("/usuarios/<int:usuario_id>/editar", methods=["GET", "POST"])
@admin_required
def editar_usuario(usuario_id):
    usuario = obtener_usuario(usuario_id)
    if usuario is None:
        flash("Usuario no encontrado.", "warning")
        return redirect(url_for("admin.usuarios"))
    if request.method == "POST":
        try:
            datos = request.form.to_dict()
            datos["activo"] = request.form.get("activo")
            perfil_anterior = obtener_aprendiz_por_usuario(usuario_id)
            campos = [
                campo for campo, valor_anterior, valor_nuevo in (
                    ("nombre", usuario["nombre"], datos.get("nombre")),
                    ("documento", usuario["documento"], datos.get("documento")),
                    ("usuario", usuario["usuario"], datos.get("usuario")),
                    ("rol", usuario["rol"], datos.get("rol")),
                    ("coordinación", usuario["coordinacion"], datos.get("coordinacion") or None),
                    ("estado", usuario["activo"], 1 if datos.get("activo") else 0),
                    (
                        "apellido",
                        perfil_anterior["apellido"] if perfil_anterior else None,
                        datos.get("apellido") or None,
                    ),
                    *(
                        (
                            campo,
                            perfil_anterior[campo] if perfil_anterior else None,
                            datos.get(campo) or None,
                        )
                        for campo in ("correo", "telefono", "programa", "ficha")
                    ),
                ) if valor_anterior != valor_nuevo
            ]
            if datos.get("pin"):
                campos.append("PIN")
            actualizar_usuario(usuario_id, datos)
            registrar_accion(
                "modificar_usuario",
                "usuario",
                usuario_id,
                "Campos modificados: " + (", ".join(campos) if campos else "ninguno"),
            )
            flash("Usuario actualizado correctamente.", "success")
            return redirect(url_for("admin.usuarios"))
        except ValueError as error:
            flash(str(error), "danger")
        except sqlite3.IntegrityError:
            flash("El usuario, documento o PIN ya está registrado.", "danger")
    return render_template(
        "admin/formulario_usuario.html",
        usuario=usuario,
        aprendiz=obtener_aprendiz_por_usuario(usuario_id),
    )


@bp.post("/usuarios/<int:usuario_id>/eliminar")
@admin_required
def eliminar_usuario(usuario_id):
    if usuario_id == session.get("usuario_id"):
        flash("No puedes desactivar tu propio usuario.", "warning")
        return redirect(url_for("admin.usuarios"))
    usuario = obtener_usuario(usuario_id)
    if usuario is None:
        flash("Usuario no encontrado.", "warning")
        return redirect(url_for("admin.usuarios"))
    try:
        desactivar_usuario(usuario_id)
    except ValueError as error:
        flash(str(error), "warning")
        return redirect(url_for("admin.usuarios"))
    registrar_accion(
        "eliminar_usuario",
        "usuario",
        usuario_id,
        "Usuario desactivado; se conserva el registro para mantener la trazabilidad.",
    )
    flash("Usuario desactivado. Su historial y auditoría se conservaron.", "success")
    return redirect(url_for("admin.usuarios"))
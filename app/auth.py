from functools import wraps

from flask import flash, redirect, session, url_for

from .models.usuarios import autenticar_por_pin


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Debes iniciar sesión.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Debes iniciar sesión.", "warning")
            return redirect(url_for("login"))
        if session.get("usuario_rol") != "administrador":
            flash("No tienes permisos para acceder a esta sección.", "danger")
            return redirect(url_for("inicio.index"))
        return view(*args, **kwargs)
    return wrapped


def coordinador_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Debes iniciar sesión.", "warning")
            return redirect(url_for("login"))
        if session.get("usuario_rol") not in ("administrador", "coordinador"):
            flash("No tienes permisos para acceder a esta sección.", "danger")
            return redirect(url_for("inicio.index"))
        return view(*args, **kwargs)
    return wrapped


def profesional_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Debes iniciar sesión.", "warning")
            return redirect(url_for("login"))
        if session.get("usuario_rol") != "psicologo":
            flash("No tienes permisos para acceder a esta sección.", "danger")
            return redirect(url_for("inicio.index"))
        return view(*args, **kwargs)
    return wrapped


def verificar_credenciales(usuario, password):
    return autenticar_por_pin(password)
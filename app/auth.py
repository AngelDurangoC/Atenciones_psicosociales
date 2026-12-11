from functools import wraps

from flask import flash, redirect, session, url_for
from werkzeug.exceptions import Forbidden


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        usuario_id = session.get("usuario_id")
        if usuario_id is None:
            flash("Debes iniciar sesión.", "warning")
            return redirect(url_for("login"))
        from .db import get_db

        usuario = get_db().execute(
            "SELECT nombre, rol, activo FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()
        if usuario is None or not usuario["activo"]:
            session.clear()
            flash("Tu sesión expiró o el usuario fue desactivado.", "warning")
            return redirect(url_for("login"))
        session["usuario_nombre"] = usuario["nombre"]
        session["usuario_rol"] = usuario["rol"]
        session.pop("usuario_pin", None)
        return view(*args, **kwargs)
    return wrapped


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if session.get("usuario_rol") not in roles:
                raise Forbidden()
            return view(*args, **kwargs)
        return wrapped
    return decorator


admin_required = roles_required("administrador")
coordinador_required = roles_required("coordinador")
profesional_required = roles_required("profesional")
aprendiz_required = roles_required("aprendiz")
aprendiz_required = roles_required("aprendiz")
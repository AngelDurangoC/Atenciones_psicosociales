"""Control de acceso por rol mediante PIN.

- Cada usuario tiene un PIN de 4 a 6 dígitos y un rol (aprendiz, profesional,
  coordinador o administrador). El rol determina las rutas permitidas.
- Tras MAX_INTENTOS PIN incorrectos seguidos, el ingreso se bloquea BLOQUEO_SEG segundos.
- La sesión caduca tras INACTIVIDAD_MAX_SEG segundos sin actividad.

El estado de bloqueo vive en memoria: es válido para una sola instancia del
servidor (desarrollo y demostración).
"""
import time
from functools import wraps

from flask import flash, redirect, session, url_for
from werkzeug.exceptions import Forbidden

INACTIVIDAD_MAX_SEG = 60 * 60   # 1 hora sin actividad cierra la sesión
MAX_INTENTOS = 3                # intentos fallidos seguidos antes del bloqueo
BLOQUEO_SEG = 5 * 60            # duración del bloqueo: 5 minutos

_estado_pin = {"fallidos": 0, "bloqueado_hasta": 0.0}


def segundos_bloqueo_restantes():
    restante = _estado_pin["bloqueado_hasta"] - time.time()
    return max(0, int(restante) + 1) if restante > 0 else 0


def registrar_intento_fallido():
    """Devuelve True si este fallo activó el bloqueo."""
    _estado_pin["fallidos"] += 1
    if _estado_pin["fallidos"] >= MAX_INTENTOS:
        _estado_pin["bloqueado_hasta"] = time.time() + BLOQUEO_SEG
        _estado_pin["fallidos"] = 0
        return True
    return False


def limpiar_intentos():
    _estado_pin["fallidos"] = 0
    _estado_pin["bloqueado_hasta"] = 0.0


def iniciar_sesion(usuario):
    session.clear()
    session["usuario_id"] = usuario["id"]
    session["usuario_nombre"] = usuario["nombre"]
    session["usuario_rol"] = usuario["rol"]
    session["ultima_actividad"] = time.time()


def _sesion_expirada():
    ultima = session.get("ultima_actividad", 0)
    return time.time() - ultima > INACTIVIDAD_MAX_SEG


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        usuario_id = session.get("usuario_id")
        if usuario_id is None:
            flash("Debes iniciar sesión.", "warning")
            return redirect(url_for("login"))
        if _sesion_expirada():
            session.clear()
            flash("Tu sesión expiró por inactividad. Ingresa de nuevo.", "warning")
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
        session["ultima_actividad"] = time.time()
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

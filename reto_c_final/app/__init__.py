import os

from flask import Flask, redirect, render_template, request, session, url_for

from .auth import (
    iniciar_sesion,
    limpiar_intentos,
    registrar_intento_fallido,
    segundos_bloqueo_restantes,
)
from .config import Config
from .db import get_db, init_app as init_db_app, init_db, seed_db


DESTINOS_POR_ROL = {
    "aprendiz": "atenciones.mis_solicitudes",
    "profesional": "aprendices.lista",
    "coordinador": "estadisticas.index",
    "administrador": "admin.usuarios",
}


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    init_db_app(app)

    with app.app_context():
        init_db()
        seed_db()

    from .routes.inicio import bp as inicio_bp
    from .routes.aprendices import bp as aprendices_bp
    from .routes.atenciones import bp as atenciones_bp
    from .routes.seguimientos import bp as seguimientos_bp
    from .routes.estadisticas import bp as estadisticas_bp
    from .routes.admin import bp as admin_bp
    from .routes.auditoria import bp as auditoria_bp

    app.register_blueprint(inicio_bp)
    app.register_blueprint(aprendices_bp, url_prefix="/aprendices")
    app.register_blueprint(atenciones_bp, url_prefix="/atenciones")
    app.register_blueprint(seguimientos_bp, url_prefix="/seguimientos")
    app.register_blueprint(estadisticas_bp, url_prefix="/estadisticas")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(auditoria_bp, url_prefix="/auditoria")

    @app.route("/login", methods=["GET", "POST"])
    @app.route("/", methods=["GET", "POST"])
    def login():
        if session.get("usuario_id"):
            usuario = get_db().execute(
                "SELECT id, nombre, rol, activo FROM usuarios WHERE id = ?",
                (session["usuario_id"],),
            ).fetchone()
            if usuario is not None and usuario["activo"]:
                iniciar_sesion(usuario)
                return redirect(url_for(DESTINOS_POR_ROL[usuario["rol"]]))
            session.clear()

        if request.method == "POST":
            restantes = segundos_bloqueo_restantes()
            if restantes:
                return render_template(
                    "login.html",
                    error=f"Demasiados intentos. Intenta de nuevo en {restantes // 60 + 1} min.",
                ), 429

            pin = request.form.get("pin", "").strip()
            if len(pin) in (4, 5, 6) and pin.isascii() and pin.isdigit():
                usuario = get_db().execute(
                    "SELECT id, nombre, rol, activo FROM usuarios WHERE pin = ? AND activo = 1",
                    (pin,),
                ).fetchone()
                if usuario is not None:
                    limpiar_intentos()
                    iniciar_sesion(usuario)
                    from .auditoria import registrar_accion
                    registrar_accion("login", "usuarios", usuario["id"])
                    return redirect(url_for(DESTINOS_POR_ROL[usuario["rol"]]))

            from .auditoria import registrar_accion
            bloqueado = registrar_intento_fallido()
            registrar_accion(
                "intento_fallido_pin",
                "usuarios",
                None,
                "PIN incorrecto" + (" - acceso bloqueado temporalmente" if bloqueado else ""),
            )
            error = "PIN inválido. Debe ser un número de 4 a 6 dígitos."
            if bloqueado:
                error = "Demasiados intentos. Acceso bloqueado por 5 minutos."
            return render_template("login.html", error=error), (429 if bloqueado else 200)
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        usuario_id = session.get("usuario_id")
        try:
            if usuario_id is not None:
                from .auditoria import registrar_accion
                registrar_accion("logout", "usuarios", usuario_id)
        except Exception:
            app.logger.exception("No fue posible auditar el cierre de sesión.")
        finally:
            session.clear()
        return redirect(url_for("login"))

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        seed_db()
        print("Base de datos inicializada.")

    return app

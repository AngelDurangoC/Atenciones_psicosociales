import os

from flask import Flask, redirect, render_template, request, session, url_for

from .config import Config
from .db import init_app as init_db_app
from .db import init_db, seed_db, get_db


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

    def panel_por_rol(rol):
        destinos = {
            "aprendiz": "atenciones.mis_solicitudes",
            "profesional": "aprendices.lista",
            "coordinador": "estadisticas.index",
            "administrador": "admin.usuarios",
        }
        return redirect(url_for(destinos[rol]))

    @app.route("/login", methods=["GET", "POST"])
    @app.route("/", methods=["GET", "POST"])
    def login():
        if session.get("usuario_id"):
            usuario = get_db().execute(
                "SELECT nombre, rol, activo FROM usuarios WHERE id = ?",
                (session["usuario_id"],),
            ).fetchone()
            if usuario is not None and usuario["activo"]:
                session["usuario_nombre"] = usuario["nombre"]
                session["usuario_rol"] = usuario["rol"]
                session.pop("usuario_pin", None)
                return panel_por_rol(usuario["rol"])
            session.clear()
        if request.method == "POST":
            pin = request.form.get("pin", "").strip()
            if len(pin) in (4, 5, 6) and pin.isascii() and pin.isdigit():
                db = get_db()
                row = db.execute(
                    "SELECT * FROM usuarios WHERE pin = ? AND activo = 1",
                    (pin,),
                ).fetchone()
                if row:
                    session.clear()
                    session["usuario_id"] = row["id"]
                    session["usuario_nombre"] = row["nombre"]
                    session["usuario_rol"] = row["rol"]
                    from .auditoria import registrar_accion
                    registrar_accion("login", "usuarios", row["id"])
                    return panel_por_rol(row["rol"])
            return render_template(
                "login.html",
                error="PIN inválido. Debe ser un número de 4 a 6 dígitos.",
                pin=pin,
            )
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
import os

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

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

    app.register_blueprint(inicio_bp)
    app.register_blueprint(aprendices_bp, url_prefix="/aprendices")
    app.register_blueprint(atenciones_bp, url_prefix="/atenciones")
    app.register_blueprint(seguimientos_bp, url_prefix="/seguimientos")
    app.register_blueprint(estadisticas_bp, url_prefix="/estadisticas")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            usuario = request.form.get("usuario", "").strip()
            password = request.form.get("password", "")
            db = get_db()
            row = db.execute(
                "SELECT * FROM usuarios WHERE usuario = ? AND activo = 1",
                (usuario,),
            ).fetchone()
            if row and check_password_hash(row["password"], password):
                session.clear()
                session["usuario_id"] = row["id"]
                session["usuario_nombre"] = row["nombre"]
                session["usuario_rol"] = row["rol"]
                return redirect(url_for("inicio.index"))
            return render_template("login.html", error="Usuario o contraseña incorrectos")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        seed_db()
        print("Base de datos inicializada.")

    return app
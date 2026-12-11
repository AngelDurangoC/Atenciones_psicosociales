import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        database = current_app.config["DATABASE"]
        Path(database).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(database)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    for table, column, definition in (
        ("usuarios", "coordinacion", "TEXT"),
        ("atenciones", "coordinacion", "TEXT"),
    ):
        table_exists = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            (table,),
        ).fetchone()
        if table_exists:
            columns = {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}
            if column not in columns:
                db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
    db.commit()

    schema_path = Path(current_app.root_path) / "schema.sql"
    db.executescript(schema_path.read_text(encoding="utf-8"))

    for table, column, definition in (
        ("usuarios", "coordinacion", "TEXT"),
        ("atenciones", "coordinacion", "TEXT"),
    ):
        columns = {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}
        if column not in columns:
            db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
    db.commit()


def seed_db():
    db = get_db()
    if db.execute("SELECT COUNT(*) AS total FROM usuarios").fetchone()["total"] == 0:
        db.execute(
            "INSERT INTO usuarios (nombre, usuario, pin, rol, coordinacion) VALUES (?, ?, ?, ?, ?)",
            ("Administrador", "admin", "000000", "administrador", "General"),
        )
        db.execute(
            "INSERT INTO usuarios (nombre, usuario, pin, rol, coordinacion) VALUES (?, ?, ?, ?, ?)",
            ("Coordinador", "coordinador", "111111", "coordinador", "General"),
        )
        db.execute(
            "INSERT INTO usuarios (nombre, usuario, pin, rol, coordinacion) VALUES (?, ?, ?, ?, ?)",
            ("Psicólogo", "psicologo", "222222", "psicologo", "General"),
        )
        db.commit()
    seed_path = Path(current_app.root_path) / "seed.sql"
    if seed_path.exists():
        db.executescript(seed_path.read_text(encoding="utf-8"))
        db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
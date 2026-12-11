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
    """Inicializa o migra la base de datos."""
    db = get_db()
    schema_path = Path(current_app.root_path) / "schema.sql"
    schema_lines = schema_path.read_text(encoding="utf-8").splitlines()
    schema_tables = []
    schema_indexes = []
    schema_triggers = []
    trigger_lines = None
    for line in schema_lines:
        normalized = line.lstrip().upper()
        if trigger_lines is not None:
            trigger_lines.append(line)
            if normalized == "END;":
                schema_triggers.append("\n".join(trigger_lines))
                trigger_lines = None
        elif normalized.startswith("CREATE TRIGGER"):
            trigger_lines = [line]
        elif normalized.startswith("CREATE ") and " INDEX " in normalized:
            schema_indexes.append(line)
        else:
            schema_tables.append(line)
    if trigger_lines is not None:
        raise ValueError("Definición incompleta de trigger en schema.sql.")
    db.executescript("\n".join(schema_tables))

    migrations = (
        ("usuarios", "coordinacion", "TEXT"),
        ("usuarios", "pin", "TEXT"),
        ("usuarios", "documento", "TEXT"),
        ("atenciones", "coordinacion", "TEXT"),
        ("atenciones", "solicitud_id", "INTEGER REFERENCES solicitudes_atencion(id) ON DELETE SET NULL"),
        ("aprendices", "usuario_id", "INTEGER REFERENCES usuarios(id) ON DELETE CASCADE"),
        ("atenciones", "observaciones", "TEXT NOT NULL DEFAULT ''"),
        ("auditoria", "usuario_nombre", "TEXT"),
        ("seguimientos", "creado_en", "TEXT"),
    )
    for table, column, definition in migrations:
        columns = {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}
        if column not in columns:
            db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

    _permitir_aprendices_sin_usuario(db)
    db.execute("DROP TRIGGER IF EXISTS auditoria_no_update")
    db.execute("DROP TRIGGER IF EXISTS auditoria_no_delete")
    db.execute(
        "UPDATE usuarios SET rol = 'profesional' WHERE rol = 'psicologo'"
    )
    db.execute(
        """UPDATE usuarios
           SET documento = (
               SELECT a.documento FROM aprendices a WHERE a.usuario_id = usuarios.id
           )
           WHERE documento IS NULL
             AND EXISTS (SELECT 1 FROM aprendices a WHERE a.usuario_id = usuarios.id)
             AND NOT EXISTS (
                 SELECT 1 FROM usuarios otro
                 WHERE otro.id != usuarios.id
                   AND otro.documento = (
                       SELECT a.documento FROM aprendices a WHERE a.usuario_id = usuarios.id
                   )
             )"""
    )
    db.execute(
        """UPDATE atenciones SET observaciones = COALESCE(NULLIF(observaciones, ''), descripcion, '')
           WHERE observaciones IS NULL OR observaciones = ''"""
    )
    db.execute(
        """UPDATE seguimientos SET creado_en = CURRENT_TIMESTAMP
           WHERE creado_en IS NULL OR creado_en = ''"""
    )
    db.execute(
        """UPDATE auditoria
           SET usuario_nombre = (
               SELECT u.nombre FROM usuarios u WHERE u.id = auditoria.usuario_id
           )
           WHERE usuario_nombre IS NULL"""
    )
    db.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_pin ON usuarios(pin)"
    )
    db.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_aprendices_usuario_id "
        "ON aprendices(usuario_id) WHERE usuario_id IS NOT NULL"
    )
    for statement in schema_indexes:
        db.execute(statement)
    for statement in schema_triggers:
        db.executescript(statement)
    db.commit()


def _permitir_aprendices_sin_usuario(db):
    usuario_id = next(
        row for row in db.execute("PRAGMA table_info(aprendices)")
        if row["name"] == "usuario_id"
    )
    if not usuario_id["notnull"]:
        return

    db.commit()
    db.execute("PRAGMA foreign_keys = OFF")
    try:
        db.execute("BEGIN")
        db.execute(
            """CREATE TABLE aprendices_migracion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER UNIQUE,
                documento TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                correo TEXT,
                telefono TEXT,
                programa TEXT,
                ficha TEXT,
                estado TEXT NOT NULL DEFAULT 'Activo',
                observaciones TEXT,
                creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            )"""
        )
        db.execute(
            """INSERT INTO aprendices_migracion
               (id, usuario_id, documento, nombre, apellido, correo, telefono,
                programa, ficha, estado, observaciones, creado_en)
               SELECT id, usuario_id, documento, nombre, apellido, correo, telefono,
                      programa, ficha, estado, observaciones, creado_en
               FROM aprendices"""
        )
        db.execute("DROP TABLE aprendices")
        db.execute("ALTER TABLE aprendices_migracion RENAME TO aprendices")
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.execute("PRAGMA foreign_keys = ON")


def seed_db():
    """Carga datos iniciales de manera idempotente."""
    db = get_db()
    seed_path = Path(current_app.root_path) / "seed.sql"
    db.executescript(seed_path.read_text(encoding="utf-8"))
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
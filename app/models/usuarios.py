from werkzeug.security import check_password_hash, generate_password_hash

from ..db import get_db


def autenticar_usuario(usuario, password):
    db = get_db()
    row = db.execute(
        "SELECT * FROM usuarios WHERE usuario = ? AND activo = 1",
        (usuario,),
    ).fetchone()
    if row and check_password_hash(row["password"], password):
        return row
    return None


def listar_usuarios():
    return get_db().execute(
        "SELECT id, nombre, usuario, rol, coordinacion, activo, creado_en FROM usuarios ORDER BY nombre"
    ).fetchall()


def obtener_usuario(usuario_id):
    return get_db().execute(
        "SELECT id, nombre, usuario, rol, coordinacion, activo, creado_en FROM usuarios WHERE id = ?",
        (usuario_id,),
    ).fetchone()


def crear_usuario(nombre, usuario, password, rol="psicologo", activo=1, coordinacion=None):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO usuarios (nombre, usuario, password, rol, activo, coordinacion) VALUES (?, ?, ?, ?, ?, ?)",
        (nombre, usuario, generate_password_hash(password), rol, activo, coordinacion),
    )
    db.commit()
    return cursor.lastrowid


def actualizar_usuario(usuario_id, nombre, usuario, rol, activo, password=None, coordinacion=None):
    db = get_db()
    if password:
        db.execute(
            "UPDATE usuarios SET nombre=?, usuario=?, rol=?, activo=?, password=?, coordinacion=? WHERE id=?",
            (nombre, usuario, rol, activo, generate_password_hash(password), coordinacion, usuario_id),
        )
    else:
        db.execute(
            "UPDATE usuarios SET nombre=?, usuario=?, rol=?, activo=?, coordinacion=? WHERE id=?",
            (nombre, usuario, rol, activo, coordinacion, usuario_id),
        )
    db.commit()
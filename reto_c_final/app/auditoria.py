import sqlite3

from flask import current_app, session

from .db import get_db


def registrar_accion(accion, entidad=None, entidad_id=None, detalle=None):
    """Registra la acción y deja constancia del fallo sin impedir el flujo."""
    usuario_id = session.get("usuario_id")
    try:
        db = get_db()
        usuario_nombre = "Sistema"
        if usuario_id is not None:
            usuario = db.execute(
                "SELECT nombre FROM usuarios WHERE id = ?", (usuario_id,)
            ).fetchone()
            if usuario is None:
                return False
            usuario_nombre = usuario["nombre"]
        db.execute(
            """INSERT INTO auditoria
               (usuario_id, usuario_nombre, accion, entidad, entidad_id, detalle)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                usuario_id,
                usuario_nombre,
                accion,
                entidad,
                entidad_id,
                detalle,
            ),
        )
        db.commit()
        return True
    except sqlite3.Error:
        if "db" in locals():
            db.rollback()
        current_app.logger.exception("No fue posible registrar la acción de auditoría: %s", accion)
        return False
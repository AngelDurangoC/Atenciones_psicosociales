from flask import session

from .db import get_db


def registrar_accion(accion, entidad=None, entidad_id=None, detalle=None):
    db = get_db()
    db.execute(
        "INSERT INTO auditoria (usuario_id, accion, entidad, entidad_id, detalle) "
        "VALUES (?, ?, ?, ?, ?)",
        (
            session.get("usuario_id"),
            accion,
            entidad,
            entidad_id,
            detalle,
        ),
    )
    db.commit()

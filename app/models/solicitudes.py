from ..db import get_db


def crear_solicitud(aprendiz_id, datos):
    tipo = (datos.get("tipo_solicitud") or "").strip()
    motivo = (datos.get("motivo") or "").strip()
    if not tipo or not motivo:
        raise ValueError("El tipo de solicitud y el motivo son obligatorios.")
    db = get_db()
    cursor = db.execute(
        """INSERT INTO solicitudes_atencion
           (aprendiz_id, fecha_cita, tipo_solicitud, motivo, descripcion)
           VALUES (?, ?, ?, ?, ?)""",
        (
            aprendiz_id,
            datos.get("fecha_cita") or None,
            tipo,
            motivo,
            datos.get("descripcion") or None,
        ),
    )
    db.commit()
    return cursor.lastrowid


def listar_solicitudes(aprendiz_id):
    return get_db().execute(
        """SELECT * FROM solicitudes_atencion
           WHERE aprendiz_id = ?
           ORDER BY fecha_solicitud DESC, id DESC""",
        (aprendiz_id,),
    ).fetchall()

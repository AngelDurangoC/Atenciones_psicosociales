from ..db import get_db


def listar_seguimientos(atencion_id=None):
    db = get_db()
    query = """SELECT s.*, a.tipo, a.fecha AS atencion_fecha,
                      p.nombre, p.apellido, p.documento,
                      u.nombre AS responsable
               FROM seguimientos s
               JOIN atenciones a ON a.id = s.atencion_id
               JOIN aprendices p ON p.id = a.aprendiz_id
               LEFT JOIN usuarios u ON u.id = s.responsable_id"""
    if atencion_id:
        return db.execute(
            query + " WHERE s.atencion_id = ? ORDER BY s.fecha ASC, s.id ASC",
            (atencion_id,),
        ).fetchall()
    return db.execute(query + " ORDER BY s.fecha DESC, s.id DESC").fetchall()


def obtener_seguimiento(seguimiento_id):
    return get_db().execute(
        """SELECT s.*, a.tipo, p.nombre, p.apellido, p.documento,
                  u.nombre AS responsable
           FROM seguimientos s
           JOIN atenciones a ON a.id = s.atencion_id
           JOIN aprendices p ON p.id = a.aprendiz_id
           LEFT JOIN usuarios u ON u.id = s.responsable_id
           WHERE s.id = ?""",
        (seguimiento_id,),
    ).fetchone()


def crear_seguimiento(datos):
    db = get_db()
    cursor = db.execute(
        """INSERT INTO seguimientos
           (atencion_id, fecha, descripcion, responsable_id, estado)
           VALUES (?, ?, ?, ?, ?)""",
        (
            datos["atencion_id"], datos["fecha"], datos["descripcion"],
            datos.get("responsable_id"), datos.get("estado", "Pendiente"),
        ),
    )
    db.commit()
    return cursor.lastrowid


def actualizar_seguimiento(seguimiento_id, datos):
    db = get_db()
    db.execute(
        """UPDATE seguimientos SET atencion_id=?, fecha=?, descripcion=?,
           responsable_id=?, estado=? WHERE id=?""",
        (
            datos["atencion_id"], datos["fecha"], datos["descripcion"],
            datos.get("responsable_id"), datos.get("estado", "Pendiente"),
            seguimiento_id,
        ),
    )
    db.commit()
from ..db import get_db


def historial_aprendiz(aprendiz_id):
    db = get_db()
    atenciones = db.execute(
        """SELECT a.*, u.nombre AS profesional
           FROM atenciones a
           LEFT JOIN usuarios u ON u.id = a.usuario_id
           WHERE a.aprendiz_id = ? ORDER BY a.fecha DESC, a.id DESC""",
        (aprendiz_id,),
    ).fetchall()
    seguimientos = db.execute(
        """SELECT s.*, a.aprendiz_id, u.nombre AS responsable
           FROM seguimientos s
           JOIN atenciones a ON a.id = s.atencion_id
           LEFT JOIN usuarios u ON u.id = s.responsable_id
           WHERE a.aprendiz_id = ? ORDER BY s.fecha DESC, s.id DESC""",
        (aprendiz_id,),
    ).fetchall()
    return {"atenciones": atenciones, "seguimientos": seguimientos}


def historial_atencion(atencion_id):
    db = get_db()
    return db.execute(
        "SELECT * FROM seguimientos WHERE atencion_id = ? ORDER BY fecha DESC",
        (atencion_id,),
    ).fetchall()
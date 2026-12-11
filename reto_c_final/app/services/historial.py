from ..db import get_db


def historial_aprendiz(aprendiz_id):
    db = get_db()
    atenciones = db.execute(
        """SELECT a.*, u.nombre AS profesional
           FROM atenciones a
           LEFT JOIN usuarios u ON u.id = a.usuario_id
           WHERE a.aprendiz_id = ? ORDER BY date(a.fecha) ASC, a.id ASC""",
        (aprendiz_id,),
    ).fetchall()
    seguimientos = db.execute(
        """SELECT s.*, a.aprendiz_id, u.nombre AS responsable
           FROM seguimientos s
           JOIN atenciones a ON a.id = s.atencion_id
           LEFT JOIN usuarios u ON u.id = s.responsable_id
           WHERE a.aprendiz_id = ? ORDER BY s.creado_en ASC, s.id ASC""",
        (aprendiz_id,),
    ).fetchall()
    cronologia = db.execute(
        """SELECT tipo_evento, fecha, creado_en, categoria, detalle,
                  observaciones, responsable
           FROM (
               SELECT 'Atención' AS tipo_evento, a.fecha AS fecha, a.creado_en AS creado_en,
                      a.tipo AS categoria, a.motivo AS detalle, a.observaciones AS observaciones,
                      u.nombre AS responsable, a.id AS registro_id
               FROM atenciones a
               LEFT JOIN usuarios u ON u.id = a.usuario_id
               WHERE a.aprendiz_id = ?
               UNION ALL
               SELECT 'Seguimiento', s.fecha, s.creado_en, a.tipo, s.descripcion,
                      NULL, u.nombre, s.id
               FROM seguimientos s
               JOIN atenciones a ON a.id = s.atencion_id
               LEFT JOIN usuarios u ON u.id = s.responsable_id
               WHERE a.aprendiz_id = ?
           )
           ORDER BY date(fecha) ASC, creado_en ASC, registro_id ASC""",
        (aprendiz_id, aprendiz_id),
    ).fetchall()
    return {
        "atenciones": atenciones,
        "seguimientos": seguimientos,
        "cronologia": cronologia,
    }


def historial_atencion(atencion_id):
    db = get_db()
    return db.execute(
        """SELECT * FROM seguimientos WHERE atencion_id = ?
           ORDER BY creado_en ASC, id ASC""",
        (atencion_id,),
    ).fetchall()
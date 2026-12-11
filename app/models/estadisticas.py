from ..db import get_db


def resumen_general():
    db = get_db()
    return {
        "aprendices": db.execute("SELECT COUNT(*) FROM aprendices").fetchone()[0],
        "atenciones": db.execute("SELECT COUNT(*) FROM atenciones").fetchone()[0],
        "seguimientos": db.execute("SELECT COUNT(*) FROM seguimientos").fetchone()[0],
        "abiertas": db.execute(
            "SELECT COUNT(*) FROM atenciones WHERE estado = 'Abierta'"
        ).fetchone()[0],
    }


def atenciones_por_tipo(profesional_id=None, coordinacion=None, desde=None, hasta=None):
    db = get_db()
    query = "SELECT tipo, COUNT(*) AS total FROM atenciones WHERE 1=1"
    params = []
    if profesional_id:
        query += " AND usuario_id = ?"; params.append(profesional_id)
    if coordinacion:
        query += " AND COALESCE(coordinacion, '') = ?"; params.append(coordinacion)
    if desde:
        query += " AND fecha >= ?"; params.append(desde)
    if hasta:
        query += " AND fecha <= ?"; params.append(hasta)
    query += " GROUP BY tipo ORDER BY total DESC"
    return db.execute(query, params).fetchall()


def atenciones_por_mes(profesional_id=None, coordinacion=None, desde=None, hasta=None):
    db = get_db()
    query = "SELECT substr(fecha, 1, 7) AS mes, COUNT(*) AS total FROM atenciones WHERE 1=1"
    params = []
    if profesional_id:
        query += " AND usuario_id = ?"; params.append(profesional_id)
    if coordinacion:
        query += " AND COALESCE(coordinacion, '') = ?"; params.append(coordinacion)
    if desde:
        query += " AND fecha >= ?"; params.append(desde)
    if hasta:
        query += " AND fecha <= ?"; params.append(hasta)
    query += " GROUP BY mes ORDER BY mes DESC LIMIT 12"
    return db.execute(query, params).fetchall()


def atenciones_por_profesional(profesional_id=None, coordinacion=None, desde=None, hasta=None):
    db = get_db()
    query = """SELECT COALESCE(u.nombre, 'Sin asignar') AS profesional,
                      COUNT(*) AS total
               FROM atenciones a
               LEFT JOIN usuarios u ON u.id = a.usuario_id
               WHERE 1=1"""
    params = []
    if profesional_id:
        query += " AND a.usuario_id = ?"; params.append(profesional_id)
    if coordinacion:
        query += " AND COALESCE(a.coordinacion, '') = ?"; params.append(coordinacion)
    if desde:
        query += " AND a.fecha >= ?"; params.append(desde)
    if hasta:
        query += " AND a.fecha <= ?"; params.append(hasta)
    query += " GROUP BY COALESCE(u.nombre, 'Sin asignar') ORDER BY total DESC"
    return db.execute(query, params).fetchall()


def atenciones_por_coordinacion(profesional_id=None, coordinacion=None, desde=None, hasta=None):
    db = get_db()
    query = """SELECT COALESCE(NULLIF(coordinacion, ''), 'Sin coordinación') AS coordinacion,
                      COUNT(*) AS total
               FROM atenciones WHERE 1=1"""
    params = []
    if profesional_id:
        query += " AND usuario_id = ?"; params.append(profesional_id)
    if coordinacion:
        query += " AND COALESCE(coordinacion, '') = ?"; params.append(coordinacion)
    if desde:
        query += " AND fecha >= ?"; params.append(desde)
    if hasta:
        query += " AND fecha <= ?"; params.append(hasta)
    query += " GROUP BY COALESCE(NULLIF(coordinacion, ''), 'Sin coordinación') ORDER BY total DESC"
    return db.execute(query, params).fetchall()


def atenciones_por_programa(profesional_id=None, coordinacion=None, desde=None, hasta=None):
    db = get_db()
    query = """SELECT COALESCE(NULLIF(p.programa, ''), 'Sin programa') AS programa,
                      COUNT(*) AS total
               FROM atenciones a
               JOIN aprendices p ON p.id = a.aprendiz_id
               WHERE 1=1"""
    params = []
    if profesional_id:
        query += " AND a.usuario_id = ?"; params.append(profesional_id)
    if coordinacion:
        query += " AND COALESCE(a.coordinacion, '') = ?"; params.append(coordinacion)
    if desde:
        query += " AND a.fecha >= ?"; params.append(desde)
    if hasta:
        query += " AND a.fecha <= ?"; params.append(hasta)
    query += " GROUP BY COALESCE(NULLIF(p.programa, ''), 'Sin programa') ORDER BY total DESC"
    return db.execute(query, params).fetchall()


def estadisticas():
    return resumen_general()
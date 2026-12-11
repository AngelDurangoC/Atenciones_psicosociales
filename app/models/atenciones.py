from ..db import get_db


def listar_atenciones(profesional_id=None, coordinacion=None, desde=None, hasta=None):
    db = get_db()
    query = """SELECT a.*, p.documento, p.nombre, p.apellido, u.nombre AS profesional
           FROM atenciones a
           JOIN aprendices p ON p.id = a.aprendiz_id
           LEFT JOIN usuarios u ON u.id = a.usuario_id
           WHERE 1 = 1"""
    params = []
    if profesional_id:
        query += " AND a.usuario_id = ?"
        params.append(profesional_id)
    if coordinacion:
        query += " AND COALESCE(a.coordinacion, '') = ?"
        params.append(coordinacion)
    if desde:
        query += " AND a.fecha >= ?"
        params.append(desde)
    if hasta:
        query += " AND a.fecha <= ?"
        params.append(hasta)
    query += " ORDER BY a.fecha DESC, a.id DESC"
    return db.execute(query, params).fetchall()


def obtener_atencion(atencion_id):
    return get_db().execute(
        """SELECT a.*, p.documento, p.nombre, p.apellido,
                  u.nombre AS profesional
           FROM atenciones a
           JOIN aprendices p ON p.id = a.aprendiz_id
           LEFT JOIN usuarios u ON u.id = a.usuario_id
           WHERE a.id = ?""",
        (atencion_id,),
    ).fetchone()


def crear_atencion(datos):
    db = get_db()
    cursor = db.execute(
        """INSERT INTO atenciones
           (aprendiz_id, usuario_id, fecha, tipo, modalidad, coordinacion, motivo, descripcion, estado)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            datos["aprendiz_id"], datos.get("usuario_id"), datos["fecha"],
            datos["tipo"], datos.get("modalidad"), datos.get("coordinacion"),
            datos["motivo"],
            datos.get("descripcion"), datos.get("estado", "Abierta"),
        ),
    )
    db.commit()
    return cursor.lastrowid


def actualizar_atencion(atencion_id, datos):
    db = get_db()
    db.execute(
        """UPDATE atenciones SET aprendiz_id=?, fecha=?, tipo=?, modalidad=?,
           coordinacion=?, motivo=?, descripcion=?, estado=? WHERE id=?""",
        (
            datos["aprendiz_id"], datos["fecha"], datos["tipo"], datos.get("modalidad"),
            datos.get("coordinacion"), datos["motivo"], datos.get("descripcion"), datos.get("estado", "Abierta"),
            atencion_id,
        ),
    )
    db.commit()
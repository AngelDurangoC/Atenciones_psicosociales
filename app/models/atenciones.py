from datetime import datetime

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
    documento = (datos.get("documento") or "").strip()
    nombre = (datos.get("aprendiz_nombre") or "").strip()
    fecha = (datos.get("fecha") or "").strip()
    motivo = (datos.get("motivo") or "").strip()
    observaciones = (datos.get("observaciones") or "").strip()
    if not documento or not nombre:
        raise ValueError("Documento y nombre del aprendiz son obligatorios.")
    if not motivo or not observaciones:
        raise ValueError("El motivo y las observaciones son obligatorios.")
    try:
        datetime.strptime(fecha, "%Y-%m-%d")
    except ValueError as error:
        raise ValueError("La fecha de atención no es válida.") from error

    profesional = db.execute(
        """SELECT id, coordinacion FROM usuarios
           WHERE id = ? AND rol = 'profesional' AND activo = 1""",
        (datos.get("usuario_id"),),
    ).fetchone()
    if profesional is None:
        raise ValueError("No hay un profesional autenticado válido para registrar la atención.")

    with db:
        aprendiz = db.execute(
            "SELECT id FROM aprendices WHERE documento = ?",
            (documento,),
        ).fetchone()
        if aprendiz is None:
            cursor = db.execute(
                """INSERT INTO aprendices (usuario_id, documento, nombre, apellido)
                   VALUES (NULL, ?, ?, '')""",
                (documento, nombre),
            )
            aprendiz_id = cursor.lastrowid
        else:
            aprendiz_id = aprendiz["id"]

        tipo = (datos.get("tipo") or "").strip() or "Atención psicosocial"
        cursor = db.execute(
            """INSERT INTO atenciones
               (aprendiz_id, usuario_id, fecha, tipo, modalidad, coordinacion,
                motivo, descripcion, observaciones, estado)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                aprendiz_id, profesional["id"], fecha,
                tipo, datos.get("modalidad") or None, profesional["coordinacion"],
                motivo, datos.get("descripcion") or None, observaciones,
                datos.get("estado", "Abierta"),
            ),
        )
    return cursor.lastrowid
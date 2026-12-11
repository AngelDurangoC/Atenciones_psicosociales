from datetime import datetime, timezone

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
            query + " WHERE s.atencion_id = ? ORDER BY s.creado_en ASC, s.id ASC",
            (atencion_id,),
        ).fetchall()
    return db.execute(query + " ORDER BY s.creado_en ASC, s.id ASC").fetchall()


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
    fecha = (datos.get("fecha") or "").strip()
    descripcion = (datos.get("descripcion") or "").strip()
    if not fecha or not descripcion:
        raise ValueError("Fecha y descripción son obligatorias.")
    try:
        datetime.strptime(fecha, "%Y-%m-%d")
    except ValueError as error:
        raise ValueError("La fecha del seguimiento no es válida.") from error

    profesional = db.execute(
        """SELECT id FROM usuarios
           WHERE id = ? AND rol = 'profesional' AND activo = 1""",
        (datos.get("responsable_id"),),
    ).fetchone()
    if profesional is None:
        raise ValueError("No hay un profesional autenticado válido para registrar el seguimiento.")
    if db.execute(
        "SELECT 1 FROM atenciones WHERE id = ?",
        (datos.get("atencion_id"),),
    ).fetchone() is None:
        raise ValueError("La atención seleccionada no existe.")

    creado_en = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")
    with db:
        cursor = db.execute(
            """INSERT INTO seguimientos
               (atencion_id, fecha, descripcion, responsable_id, estado, creado_en)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                datos["atencion_id"], fecha, descripcion,
                profesional["id"], datos.get("estado", "Pendiente"), creado_en,
            ),
        )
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
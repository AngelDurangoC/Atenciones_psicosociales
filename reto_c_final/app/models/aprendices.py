from ..db import get_db


def listar_aprendices(busqueda=None):
    db = get_db()
    if busqueda:
        termino = f"%{busqueda}%"
        return db.execute(
            """SELECT * FROM aprendices
               WHERE documento LIKE ? OR nombre LIKE ? OR apellido LIKE ? OR ficha LIKE ?
                  OR COALESCE(nombre, '') || ' ' || COALESCE(apellido, '') LIKE ?
               ORDER BY nombre, apellido""",
            (termino, termino, termino, termino, termino),
        ).fetchall()
    return db.execute("SELECT * FROM aprendices ORDER BY nombre, apellido").fetchall()


def obtener_aprendiz(aprendiz_id):
    return get_db().execute(
        "SELECT * FROM aprendices WHERE id = ?", (aprendiz_id,)
    ).fetchone()


def crear_aprendiz(datos):
    db = get_db()
    cursor = db.execute(
        """INSERT INTO aprendices
           (documento, nombre, apellido, correo, telefono, programa, ficha, estado, observaciones)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            datos["documento"].strip(), datos["nombre"].strip(), datos["apellido"].strip(),
            datos.get("correo"), datos.get("telefono"), datos.get("programa"),
            datos.get("ficha"), datos.get("estado", "Activo"), datos.get("observaciones"),
        ),
    )
    db.commit()
    return cursor.lastrowid


def actualizar_aprendiz(aprendiz_id, datos):
    db = get_db()
    db.execute(
        """UPDATE aprendices SET documento=?, nombre=?, apellido=?, correo=?, telefono=?,
           programa=?, ficha=?, estado=?, observaciones=? WHERE id=?""",
        (
            datos["documento"].strip(), datos["nombre"].strip(), datos["apellido"].strip(),
            datos.get("correo"), datos.get("telefono"), datos.get("programa"),
            datos.get("ficha"), datos.get("estado", "Activo"), datos.get("observaciones"),
            aprendiz_id,
        ),
    )
    db.commit()
import re

from ..db import get_db


ROLES_VALIDOS = ("aprendiz", "profesional", "coordinador", "administrador")


def validar_pin(pin, requerido=True):
    if not pin and not requerido:
        return
    if not isinstance(pin, str) or re.fullmatch(r"[0-9]{4,6}", pin) is None:
        raise ValueError("El PIN debe contener entre 4 y 6 dígitos.")


def listar_usuarios(rol=None):
    query = (
        "SELECT id, nombre, documento, usuario, rol, coordinacion, activo, creado_en "
        "FROM usuarios"
    )
    params = ()
    if rol:
        query += " WHERE rol = ?"
        params = (rol,)
    return get_db().execute(query + " ORDER BY nombre", params).fetchall()


def obtener_usuario(usuario_id):
    return get_db().execute(
        "SELECT id, nombre, documento, usuario, rol, coordinacion, activo, creado_en "
        "FROM usuarios WHERE id = ?",
        (usuario_id,),
    ).fetchone()


def obtener_aprendiz_por_usuario(usuario_id):
    return get_db().execute(
        "SELECT * FROM aprendices WHERE usuario_id = ?",
        (usuario_id,),
    ).fetchone()


def obtener_usuario_por_aprendiz(aprendiz_id):
    return get_db().execute(
        """SELECT u.* FROM usuarios u
           JOIN aprendices a ON a.usuario_id = u.id
           WHERE a.id = ?""",
        (aprendiz_id,),
    ).fetchone()


def _guardar_perfil_aprendiz(db, usuario_id, datos):
    documento = (datos.get("documento") or "").strip()
    apellido = (datos.get("apellido") or "").strip()
    if not documento or not apellido:
        raise ValueError("Documento y apellido son obligatorios para el perfil de aprendiz.")

    aprendiz = db.execute(
        "SELECT id FROM aprendices WHERE usuario_id = ?",
        (usuario_id,),
    ).fetchone()
    if aprendiz is None:
        aprendiz = db.execute(
            "SELECT id, usuario_id FROM aprendices WHERE documento = ?",
            (documento,),
        ).fetchone()
        if aprendiz is not None and aprendiz["usuario_id"] is not None:
            raise ValueError("El documento ya está vinculado a otro usuario.")
    valores = (
        documento,
        (datos.get("nombre") or "").strip(),
        apellido,
        datos.get("correo") or None,
        datos.get("telefono") or None,
        datos.get("programa") or None,
        datos.get("ficha") or None,
    )
    if aprendiz:
        db.execute(
            """UPDATE aprendices SET documento=?, nombre=?, apellido=?, correo=?,
               telefono=?, programa=?, ficha=?, usuario_id=? WHERE id=?""",
            (*valores, usuario_id, aprendiz["id"]),
        )
    else:
        db.execute(
            """INSERT INTO aprendices
               (usuario_id, documento, nombre, apellido, correo, telefono, programa, ficha)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (usuario_id, *valores),
        )


def crear_usuario(datos):
    db = get_db()
    rol = datos.get("rol")
    if rol not in ROLES_VALIDOS:
        raise ValueError("Rol inválido.")
    pin = (datos.get("pin") or "").strip()
    validar_pin(pin)
    if not (datos.get("nombre") or "").strip() or not (datos.get("usuario") or "").strip():
        raise ValueError("Nombre y usuario son obligatorios.")
    documento = (datos.get("documento") or "").strip()
    if not documento:
        raise ValueError("El documento es obligatorio.")

    with db:
        cursor = db.execute(
            """INSERT INTO usuarios
               (nombre, documento, usuario, pin, rol, activo, coordinacion)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                datos["nombre"].strip(),
                documento,
                datos["usuario"].strip(),
                pin,
                rol,
                1 if datos.get("activo") else 0,
                datos.get("coordinacion") or None,
            ),
        )
        usuario_id = cursor.lastrowid
        if rol == "aprendiz":
            _guardar_perfil_aprendiz(db, usuario_id, datos)
    return usuario_id


def actualizar_usuario(usuario_id, datos):
    db = get_db()
    rol = datos.get("rol")
    if rol not in ROLES_VALIDOS:
        raise ValueError("Rol inválido.")
    pin = (datos.get("pin") or "").strip()
    validar_pin(pin, requerido=False)
    if not (datos.get("nombre") or "").strip() or not (datos.get("usuario") or "").strip():
        raise ValueError("Nombre y usuario son obligatorios.")
    documento = (datos.get("documento") or "").strip()
    if not documento:
        raise ValueError("El documento es obligatorio.")

    with db:
        actual = db.execute(
            "SELECT rol, activo FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()
        if actual is None:
            raise ValueError("Usuario no encontrado.")
        if (
            actual["rol"] == "administrador"
            and actual["activo"]
            and (rol != "administrador" or not datos.get("activo"))
            and db.execute(
                """SELECT COUNT(*) FROM usuarios
                   WHERE rol = 'administrador' AND activo = 1 AND id != ?""",
                (usuario_id,),
            ).fetchone()[0] == 0
        ):
            raise ValueError("No se puede desactivar o cambiar el último administrador activo.")
        if pin:
            db.execute(
                """UPDATE usuarios SET nombre=?, documento=?, usuario=?, rol=?, activo=?,
                   coordinacion=?, pin=? WHERE id=?""",
                (
                    datos["nombre"].strip(), documento, datos["usuario"].strip(), rol,
                    1 if datos.get("activo") else 0, datos.get("coordinacion") or None,
                    pin, usuario_id,
                ),
            )
        else:
            db.execute(
                """UPDATE usuarios SET nombre=?, documento=?, usuario=?, rol=?, activo=?,
                   coordinacion=? WHERE id=?""",
                (
                    datos["nombre"].strip(), documento, datos["usuario"].strip(), rol,
                    1 if datos.get("activo") else 0, datos.get("coordinacion") or None,
                    usuario_id,
                ),
            )
        if db.execute("SELECT changes()").fetchone()[0] == 0:
            raise ValueError("Usuario no encontrado.")
        if rol == "aprendiz":
            _guardar_perfil_aprendiz(db, usuario_id, datos)


def desactivar_usuario(usuario_id):
    db = get_db()
    with db:
        usuario = db.execute(
            "SELECT rol, activo FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()
        if usuario is None:
            raise ValueError("Usuario no encontrado.")
        if usuario["rol"] == "administrador" and usuario["activo"] and db.execute(
            """SELECT COUNT(*) FROM usuarios
               WHERE rol = 'administrador' AND activo = 1 AND id != ?""",
            (usuario_id,),
        ).fetchone()[0] == 0:
            raise ValueError("No se puede desactivar el último administrador activo.")
        db.execute("UPDATE usuarios SET activo = 0 WHERE id = ?", (usuario_id,))

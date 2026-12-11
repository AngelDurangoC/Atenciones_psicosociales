from flask import Blueprint, render_template, request

from ..auth import admin_required
from ..models.usuarios import listar_usuarios
from ..db import get_db


bp = Blueprint("auditoria", __name__)


@bp.route("/")
@admin_required
def index():
    db = get_db()
    usuario_id = request.args.get("usuario", type=int)
    accion = request.args.get("accion")
    query = """
        SELECT a.*, u.nombre AS usuario_nombre 
        FROM auditoria a 
        LEFT JOIN usuarios u ON u.id = a.usuario_id
        WHERE 1=1
    """
    params = []
    if usuario_id:
        query += " AND a.usuario_id = ?"
        params.append(usuario_id)
    if accion:
        query += " AND a.accion = ?"
        params.append(accion)
    query += " ORDER BY a.fecha DESC, a.id DESC"
    registros = db.execute(query, params).fetchall()
    return render_template("auditoria/index.html", registros=registros, usuarios=listar_usuarios())

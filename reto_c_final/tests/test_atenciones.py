"""PA-01: Registrar atención válida."""
from app.db import get_db  # noqa: F401  (usado vía fixture db)


def test_pa01_registrar_atencion_valida(app, ingresar):
    client = ingresar("profesional")
    with app.app_context():
        from app.db import get_db as obtener
        antes = obtener().execute("SELECT COUNT(*) FROM atenciones").fetchone()[0]

    respuesta = client.post("/atenciones/nueva", data={
        "documento": "1020304050",
        "aprendiz_nombre": "Laura Pérez",
        "fecha": "2026-12-01",
        "tipo": "Individual",
        "modalidad": "Presencial",
        "motivo": "Estrés académico",
        "observaciones": "Se acuerda seguimiento en dos semanas.",
    })

    assert respuesta.status_code == 302
    with app.app_context():
        from app.db import get_db as obtener
        db = obtener()
        despues = db.execute("SELECT COUNT(*) FROM atenciones").fetchone()[0]
        registro = db.execute(
            """SELECT a.motivo, a.usuario_id, p.documento
               FROM atenciones a JOIN aprendices p ON p.id = a.aprendiz_id
               ORDER BY a.id DESC LIMIT 1"""
        ).fetchone()
    assert despues == antes + 1
    assert registro["motivo"] == "Estrés académico"
    assert registro["documento"] == "1020304050"
    assert registro["usuario_id"] is not None  # profesional responsable registrado

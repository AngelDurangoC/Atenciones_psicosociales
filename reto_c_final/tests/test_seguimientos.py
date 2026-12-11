"""PA-03: Registrar seguimiento asociado a la atención inicial."""


def test_pa03_registrar_seguimiento_actualiza_historia(app, ingresar, db):
    client = ingresar("profesional")
    with app.app_context():
        from app.db import get_db
        atencion_id = get_db().execute(
            "SELECT id FROM atenciones ORDER BY id LIMIT 1"
        ).fetchone()["id"]
        antes = get_db().execute("SELECT COUNT(*) FROM seguimientos").fetchone()[0]

    respuesta = client.post(f"/seguimientos/atencion/{atencion_id}/nuevo", data={
        "fecha": "2026-12-05",
        "descripcion": "Se revisan avances del plan acordado.",
        "estado": "Completado",
    })

    assert respuesta.status_code == 302
    with app.app_context():
        from app.db import get_db
        from app.services.historial import historial_aprendiz
        despues = get_db().execute("SELECT COUNT(*) FROM seguimientos").fetchone()[0]
        responsable = get_db().execute(
            "SELECT responsable_id FROM seguimientos ORDER BY id DESC LIMIT 1"
        ).fetchone()["responsable_id"]
        aprendiz_id = get_db().execute(
            "SELECT aprendiz_id FROM atenciones WHERE id = ?", (atencion_id,)
        ).fetchone()["aprendiz_id"]
        descripciones = [s["descripcion"] for s in historial_aprendiz(aprendiz_id)["seguimientos"]]
    assert despues == antes + 1
    assert responsable is not None  # autoría del profesional conservada
    assert "Se revisan avances del plan acordado." in descripciones

"""PA-02 (buscar aprendiz existente) y PA-06 (antecedentes consolidados)."""
from app.services.historial import historial_aprendiz


def _aprendiz_demo(app):
    from app.db import get_db
    with app.app_context():
        return get_db().execute(
            "SELECT id FROM aprendices WHERE documento = '00000000'"
        ).fetchone()["id"]


def test_pa02_buscar_aprendiz_existente_muestra_historial(app, ingresar):
    client = ingresar("profesional")
    aprendiz_id = _aprendiz_demo(app)

    lista = client.get("/aprendices/?q=00000000")
    assert lista.status_code == 200
    assert b"Aprendiz" in lista.data

    detalle = client.get(f"/aprendices/{aprendiz_id}")
    assert detalle.status_code == 200
    assert "Consulta de orientación inicial".encode() in detalle.data


def test_pa06_consultar_antecedentes_completos(app):
    aprendiz_id = _aprendiz_demo(app)
    with app.app_context():
        historial = historial_aprendiz(aprendiz_id)
        assert len(historial["atenciones"]) >= 1
        assert len(historial["seguimientos"]) >= 1
        # La cronología consolida atenciones y seguimientos en un solo listado.
        assert len(historial["cronologia"]) == (
            len(historial["atenciones"]) + len(historial["seguimientos"])
        )

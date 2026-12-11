"""PA-04: Consultar atenciones por profesional."""


def test_pa04_atenciones_por_profesional_resultado_correcto(app, ingresar):
    client = ingresar("coordinador")
    from app.db import get_db
    from app.models.estadisticas import atenciones_por_profesional

    with app.app_context():
        profesional = get_db().execute(
            "SELECT id, nombre FROM usuarios WHERE rol = 'profesional'"
        ).fetchone()
        esperado = get_db().execute(
            "SELECT COUNT(*) FROM atenciones WHERE usuario_id = ?", (profesional["id"],)
        ).fetchone()[0]
        filas = atenciones_por_profesional(profesional_id=profesional["id"])
        total = sum(fila["total"] for fila in filas)

    assert total == esperado
    respuesta = client.get(f"/estadisticas/?profesional={profesional['id']}")
    assert respuesta.status_code == 200

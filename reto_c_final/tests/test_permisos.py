"""PA-05: Usuario sin permisos intenta acceder. Y pruebas del control de PIN."""
from app.auth import MAX_INTENTOS, _estado_pin


def test_pa05_profesional_no_puede_ver_estadisticas(ingresar):
    client = ingresar("profesional")
    respuesta = client.get("/estadisticas/")
    assert respuesta.status_code == 403


def test_pa05_aprendiz_no_puede_ver_auditoria(ingresar):
    client = ingresar("aprendiz")
    assert client.get("/auditoria/").status_code == 403


def test_pa05_anonimo_es_redirigido_al_login(client):
    respuesta = client.get("/atenciones/")
    assert respuesta.status_code == 302
    assert "/" in respuesta.headers["Location"]


def test_pin_incorrecto_no_inicia_sesion(client):
    respuesta = client.post("/", data={"pin": "999999"})
    assert respuesta.status_code == 200
    assert "PIN inválido".encode() in respuesta.data


def test_bloqueo_tras_tres_intentos_fallidos(client):
    for _ in range(MAX_INTENTOS):
        client.post("/", data={"pin": "999999"})
    respuesta = client.post("/", data={"pin": "222222"})  # PIN correcto, pero bloqueado
    assert respuesta.status_code == 429
    assert _estado_pin["bloqueado_hasta"] > 0


def test_sesion_expira_por_inactividad(app, ingresar):
    import time
    client = ingresar("administrador")
    with client.session_transaction() as sesion:
        sesion["ultima_actividad"] = time.time() - (60 * 60 + 5)
    respuesta = client.get("/admin/usuarios")
    assert respuesta.status_code == 302
    with client.session_transaction() as sesion:
        assert "usuario_id" not in sesion


def test_cada_rol_tiene_su_pin(ingresar):
    for rol, destino in [
        ("aprendiz", "/atenciones/mis-solicitudes"),
        ("profesional", "/aprendices/"),
        ("coordinador", "/estadisticas/"),
        ("administrador", "/admin/usuarios"),
    ]:
        client = ingresar(rol)
        assert client.get(destino).status_code == 200, rol
        client.post("/logout")

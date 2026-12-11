import pytest

from app import create_app
from app.auth import limpiar_intentos

PINS = {
    "administrador": "000000",
    "coordinador": "111111",
    "profesional": "222222",
    "aprendiz": "333333",
}


@pytest.fixture
def app(tmp_path):
    limpiar_intentos()
    application = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "prueba.db"),
        "SECRET_KEY": "pruebas",
    })
    yield application
    limpiar_intentos()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def ingresar(client):
    """Ingresa con el PIN de un rol y devuelve el cliente autenticado."""
    def _ingresar(rol):
        respuesta = client.post("/", data={"pin": PINS[rol]})
        assert respuesta.status_code == 302, f"No fue posible ingresar como {rol}"
        return client
    return _ingresar


@pytest.fixture
def db(app):
    from app.db import get_db
    with app.app_context():
        yield get_db()

"""Versión para celular: modo app (iPhone) y listas largas con "Ver más"."""
import json
import os

import pytest

from app import create_app
from app.extensions import db
from app.models import Usuario, Cliente
from config import Config


class ConfigMovil(Config):
    TESTING = True
    DB_NAME = "pytest-movil.db"
    WTF_CSRF_ENABLED = False


@pytest.fixture
def app():
    app = create_app(ConfigMovil)
    with app.app_context():
        db.drop_all()
        db.create_all()
        u = Usuario(usuario="alejo", nombre="Alejo", rol="superadmin", totp_activo=True, debe_cambiar_password=False)
        u.fijar_password("clave-de-prueba-123")
        db.session.add(u)
        db.session.add_all([Cliente(nombre=f"Clienta {i:02d}", telefono=f"30012345{i:02d}") for i in range(35)])
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
    os.remove(app.config["DB_PATH"])


def entrar(app):
    with app.app_context():
        uid = Usuario.query.filter_by(usuario="alejo").first().get_id()
    c = app.test_client()
    with c.session_transaction() as s:
        s["_user_id"] = uid
        s["_fresh"] = True
    return c


def test_se_puede_instalar_como_app(app):
    c = app.test_client()
    login = c.get("/login").get_data(as_text=True)          # el ícono también sirve antes de iniciar sesión
    for etiqueta in ('rel="manifest"', 'rel="apple-touch-icon"', 'apple-mobile-web-app-capable'):
        assert etiqueta in login
    manifiesto = json.loads(c.get("/static/manifest.webmanifest").get_data(as_text=True))
    assert manifiesto["display"] == "standalone" and manifiesto["start_url"] == "/"
    for icono in manifiesto["icons"]:
        assert c.get(icono["src"]).status_code == 200
    assert c.get("/static/img/apple-touch-icon.png").status_code == 200


def test_tablas_se_vuelven_tarjetas(app):
    c = entrar(app)
    pagina = c.get("/clientes/").get_data(as_text=True)
    assert "js/movil.js" in pagina
    assert c.get("/static/js/movil.js").status_code == 200


def test_lista_larga_muestra_30_y_ver_mas(app):
    c = entrar(app)
    pagina = c.get("/clientes/").get_data(as_text=True)
    assert pagina.count('class="fila-extra"') == 5             # 35 clientes: 30 a la vista, 5 tras "Ver más"
    assert "Ver 5 clientes más" in pagina
    assert "boton-filtros" in pagina

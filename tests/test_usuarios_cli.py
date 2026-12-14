"""Comandos de usuarios: reiniciar la contraseña de alguien que la olvidó."""
import os
import re

import pytest

from app import create_app
from app.extensions import db
from app.models import Usuario
from config import Config


class ConfigCli(Config):
    TESTING = True
    DB_NAME = "pytest-cli.db"


@pytest.fixture
def app():
    app = create_app(ConfigCli)
    with app.app_context():
        db.drop_all()
        db.create_all()
        u = Usuario(usuario="adminbrayan", nombre="Brayan Campo", rol="admin",
                    totp_activo=True, debe_cambiar_password=False, intentos_fallidos=5)
        u.fijar_password("la-que-olvido-123")
        db.session.add(u)
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
    os.remove(app.config["DB_PATH"])


def test_reiniciar_password(app):
    with app.app_context():
        version = Usuario.query.first().version_sesion
    salida = app.test_cli_runner().invoke(args=["reiniciar-password", "adminbrayan"]).output
    nueva = re.search(r"Contraseña temporal: (\S+)", salida).group(1)
    with app.app_context():
        u = Usuario.query.first()
        assert u.verificar_password(nueva) and not u.verificar_password("la-que-olvido-123")
        assert u.debe_cambiar_password and u.intentos_fallidos == 0
        assert u.version_sesion > version               # cierra sus sesiones abiertas


def test_usuario_que_no_existe(app):
    resultado = app.test_cli_runner().invoke(args=["reiniciar-password", "nadie"])
    assert resultado.exit_code != 0 and "No existe" in resultado.output

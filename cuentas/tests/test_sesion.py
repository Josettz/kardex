import pytest
from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.test import APIClient

SESION = "/api/sesion/"
CREDENCIALES = {"usuario": "ana", "clave": "clave-ficticia"}


@pytest.fixture(autouse=True)
def reiniciar_limite():
    cache.clear()


@pytest.fixture
def ana(db):
    return User.objects.create_user("ana", password=CREDENCIALES["clave"])


def test_iniciar_y_cerrar_sesion(ana):
    api = APIClient()
    assert api.get(SESION).data == {"usuario": None, "permisos": []}
    assert api.post(SESION, CREDENCIALES).data["usuario"] == "ana"
    assert api.get("/api/productos/").status_code == 200
    assert api.delete(SESION).status_code == 204
    assert api.get("/api/productos/").status_code == 403


def test_credenciales_incorrectas_no_dicen_cual_fallo(ana):
    api = APIClient()
    clave = api.post(SESION, {**CREDENCIALES, "clave": "otra"})
    usuario = api.post(SESION, {**CREDENCIALES, "usuario": "nadie"})
    assert clave.status_code == usuario.status_code == 400
    assert clave.data == usuario.data


def test_iniciar_sesion_exige_token_csrf(ana):
    api = APIClient(enforce_csrf_checks=True)
    assert api.post(SESION, CREDENCIALES).status_code == 403

    api.get(SESION)
    token = api.cookies["csrftoken"].value
    assert api.post(SESION, CREDENCIALES, headers={"X-CSRFToken": token}).status_code == 200


def test_limita_los_intentos(ana):
    api = APIClient()
    codigos = [api.post(SESION, {**CREDENCIALES, "clave": "x"}).status_code for _ in range(11)]
    assert codigos == [400] * 10 + [429]
    assert api.get(SESION).status_code == 200

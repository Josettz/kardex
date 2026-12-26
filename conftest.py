import pytest
from django.contrib.auth.models import Permission, User
from rest_framework.test import APIClient

from inventario.models import Categoria, Producto
from ventas.models import Cliente


@pytest.fixture
def usuario(db):
    return User.objects.create_user("consulta")


@pytest.fixture
def bodeguero(db):
    usuario = User.objects.create_user("bodeguero")
    usuario.user_permissions.add(Permission.objects.get(codename="add_movimiento"))
    return usuario


@pytest.fixture
def admin(db):
    return User.objects.create_superuser("admin")


@pytest.fixture
def cliente():
    """Devuelve un cliente de la API ya autenticado como el usuario indicado."""

    def _cliente(usuario=None):
        api = APIClient()
        if usuario:
            api.force_authenticate(usuario)
        return api

    return _cliente


@pytest.fixture
def producto(db):
    return Producto.objects.create(
        sku="LLA-001",
        nombre="Llanta 205/55 R16",
        categoria=Categoria.objects.create(nombre="Llantas"),
        precio="85.50",
        stock=10,
        stock_minimo=3,
    )


@pytest.fixture
def vendedor(db):
    usuario = User.objects.create_user("vendedor")
    usuario.user_permissions.add(Permission.objects.get(codename="add_venta"))
    return usuario


@pytest.fixture
def comprador(db):
    return Cliente.objects.create(nombre="María Ejemplo", identificacion="1710034065")

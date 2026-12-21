from concurrent.futures import ThreadPoolExecutor

import pytest
from django.contrib.auth.models import User
from django.db import connection

from inventario.models import Categoria, Movimiento, Producto
from inventario.servicios import MovimientoInvalido, StockInsuficiente, registrar_movimiento


def mover(producto, usuario, tipo, cantidad):
    return registrar_movimiento(
        producto_id=producto.pk, tipo=tipo, cantidad=cantidad, motivo="prueba", usuario=usuario
    )


def test_entrada_suma_y_salida_resta(producto, usuario):
    entrada = mover(producto, usuario, "entrada", 5)
    salida = mover(producto, usuario, "salida", 12)

    producto.refresh_from_db()
    assert (entrada.saldo, salida.saldo, producto.stock) == (15, 3, 3)


def test_se_puede_vaciar_el_stock(producto, usuario):
    assert mover(producto, usuario, "salida", 10).saldo == 0


def test_salida_mayor_al_stock_no_cambia_nada(producto, usuario):
    with pytest.raises(StockInsuficiente):
        mover(producto, usuario, "salida", 11)

    producto.refresh_from_db()
    assert producto.stock == 10
    assert not Movimiento.objects.exists()


@pytest.mark.parametrize(("tipo", "cantidad"), [("entrada", 0), ("salida", -1), ("ajuste", 1)])
def test_rechaza_datos_invalidos(producto, usuario, tipo, cantidad):
    with pytest.raises(MovimientoInvalido):
        mover(producto, usuario, tipo, cantidad)


def test_producto_inactivo_no_admite_movimientos(producto, usuario):
    producto.activo = False
    producto.save()
    with pytest.raises(MovimientoInvalido):
        mover(producto, usuario, "entrada", 1)


@pytest.mark.django_db(transaction=True)
def test_salidas_simultaneas_no_venden_de_mas():
    if not connection.features.has_select_for_update:
        pytest.skip("SQLite no bloquea filas; esta prueba corre con PostgreSQL.")
    usuario = User.objects.create_user("bodeguero")
    producto = Producto.objects.create(
        sku="A", nombre="A", categoria=Categoria.objects.create(nombre="C"), precio=1, stock=5
    )

    def vender(_):
        try:
            mover(producto, usuario, "salida", 1)
            return True
        except StockInsuficiente:
            return False
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=10) as hilos:
        resultados = list(hilos.map(vender, range(20)))

    producto.refresh_from_db()
    assert resultados.count(True) == 5
    assert producto.stock == 0
    assert Movimiento.objects.count() == 5

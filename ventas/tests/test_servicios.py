from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from django.contrib.auth.models import User
from django.db import connection

from inventario.models import Categoria, Movimiento, Producto
from inventario.servicios import StockInsuficiente
from ventas.models import Venta
from ventas.servicios import VentaInvalida, anular_venta, registrar_venta


@pytest.fixture
def otro_producto(producto):
    return Producto.objects.create(
        sku="ACE-001", nombre="Aceite", categoria=producto.categoria, precio="0.10", stock=2
    )


def test_calcula_importes_y_descuenta_stock(producto, comprador, usuario):
    venta = registrar_venta(items=[(producto.pk, 2)], cliente=comprador, usuario=usuario)

    producto.refresh_from_db()
    assert (venta.subtotal, venta.iva, venta.total) == (
        Decimal("171.00"),
        Decimal("25.65"),
        Decimal("196.65"),
    )
    assert producto.stock == 8
    assert Movimiento.objects.get().motivo == f"Venta {venta.pk}"


def test_el_iva_redondea_medio_centavo_hacia_arriba(otro_producto, usuario):
    # 0,10 × 15 % = 0,015
    assert registrar_venta(items=[(otro_producto.pk, 1)], usuario=usuario).iva == Decimal("0.02")


def test_une_las_lineas_del_mismo_producto(producto, usuario):
    venta = registrar_venta(items=[(producto.pk, 1), (producto.pk, 2)], usuario=usuario)
    assert venta.detalles.get().cantidad == 3


def test_si_falta_stock_no_se_guarda_nada(producto, otro_producto, usuario):
    with pytest.raises(StockInsuficiente):
        registrar_venta(items=[(producto.pk, 1), (otro_producto.pk, 3)], usuario=usuario)

    producto.refresh_from_db()
    assert producto.stock == 10
    assert not Venta.objects.exists()
    assert not Movimiento.objects.exists()


@pytest.mark.parametrize("cantidades", [[], [0], [-1]])
def test_rechaza_ventas_vacias_o_sin_unidades(producto, usuario, cantidades):
    with pytest.raises(VentaInvalida):
        registrar_venta(items=[(producto.pk, c) for c in cantidades], usuario=usuario)


def test_cambiar_precio_o_iva_no_altera_ventas_pasadas(producto, usuario, settings):
    venta = registrar_venta(items=[(producto.pk, 1)], usuario=usuario)
    producto.precio = 1
    producto.save()
    settings.PORCENTAJE_IVA = Decimal("12")

    venta.refresh_from_db()
    assert venta.porcentaje_iva == 15
    assert venta.detalles.get().precio_unitario == Decimal("85.50")


def test_anular_devuelve_el_stock_una_sola_vez(producto, usuario):
    venta = registrar_venta(items=[(producto.pk, 4)], usuario=usuario)
    anular_venta(venta_id=venta.pk, usuario=usuario)
    with pytest.raises(VentaInvalida):
        anular_venta(venta_id=venta.pk, usuario=usuario)

    producto.refresh_from_db()
    assert producto.stock == 10
    assert Movimiento.objects.count() == 2


@pytest.mark.django_db(transaction=True)
def test_ventas_cruzadas_no_se_bloquean_ni_venden_de_mas():
    """Piden los mismos productos en orden opuesto: sin un orden fijo habría interbloqueo."""
    if not connection.features.has_select_for_update:
        pytest.skip("SQLite no bloquea filas; esta prueba corre con PostgreSQL.")
    usuario = User.objects.create_user("vendedor")
    categoria = Categoria.objects.create(nombre="C")
    a, b = (
        Producto.objects.create(sku=s, nombre=s, categoria=categoria, precio=1, stock=10)
        for s in "AB"
    )

    def vender(numero):
        items = [(a.pk, 1), (b.pk, 1)]
        try:
            registrar_venta(items=items if numero % 2 else items[::-1], usuario=usuario)
            return True
        except StockInsuficiente:
            return False
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=10) as hilos:
        resultados = list(hilos.map(vender, range(30)))

    assert resultados.count(True) == 10
    assert set(Producto.objects.values_list("stock", flat=True)) == {0}

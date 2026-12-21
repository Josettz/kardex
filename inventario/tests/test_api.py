import pytest

from inventario.models import Movimiento, Producto

PRODUCTOS = "/api/productos/"
MOVIMIENTOS = "/api/movimientos/"


def salida(producto, cantidad=4):
    return {"producto": producto.pk, "tipo": "salida", "cantidad": cantidad, "motivo": "Venta"}


@pytest.mark.parametrize("ruta", [PRODUCTOS, MOVIMIENTOS, "/api/categorias/"])
def test_exige_iniciar_sesion(cliente, db, ruta):
    assert cliente().get(ruta).status_code == 403


def test_usuario_sin_permiso_solo_consulta(cliente, usuario, producto):
    api = cliente(usuario)
    assert api.get(PRODUCTOS).status_code == 200
    assert api.post(MOVIMIENTOS, salida(producto)).status_code == 403
    assert api.delete(f"{PRODUCTOS}{producto.pk}/").status_code == 403


def test_bodeguero_registra_una_salida(cliente, bodeguero, producto):
    respuesta = cliente(bodeguero).post(MOVIMIENTOS, salida(producto))

    assert respuesta.status_code == 201
    assert respuesta.data["saldo"] == 6
    assert respuesta.data["usuario"] == "bodeguero"


def test_stock_insuficiente_devuelve_400_con_explicacion(cliente, bodeguero, producto):
    respuesta = cliente(bodeguero).post(MOVIMIENTOS, salida(producto, 11))

    assert respuesta.status_code == 400
    assert "Stock insuficiente" in str(respuesta.data["detail"])


def test_el_stock_no_se_edita_directamente(cliente, admin, producto):
    respuesta = cliente(admin).patch(f"{PRODUCTOS}{producto.pk}/", {"stock": 999})

    producto.refresh_from_db()
    assert respuesta.status_code == 200
    assert producto.stock == 10


@pytest.mark.parametrize("metodo", ["put", "patch", "delete"])
def test_los_movimientos_son_inmutables(cliente, admin, producto, metodo):
    api = cliente(admin)
    pk = api.post(MOVIMIENTOS, salida(producto)).data["id"]

    assert getattr(api, metodo)(f"{MOVIMIENTOS}{pk}/").status_code == 405
    assert Movimiento.objects.count() == 1


def test_no_se_borra_un_producto_con_historial(cliente, admin, producto):
    api = cliente(admin)
    api.post(MOVIMIENTOS, salida(producto))

    assert api.delete(f"{PRODUCTOS}{producto.pk}/").status_code == 409
    assert Producto.objects.filter(pk=producto.pk).exists()


def test_rechaza_precio_negativo(cliente, admin, producto):
    respuesta = cliente(admin).patch(f"{PRODUCTOS}{producto.pk}/", {"precio": "-1"})
    assert respuesta.status_code == 400


def test_stock_bajo_incluye_el_limite_y_excluye_inactivos(cliente, usuario, producto):
    ruta = f"{PRODUCTOS}stock-bajo/"
    api = cliente(usuario)
    assert api.get(ruta).data["count"] == 0

    Producto.objects.update(stock=3)
    assert api.get(ruta).data["count"] == 1

    Producto.objects.update(activo=False)
    assert api.get(ruta).data["count"] == 0

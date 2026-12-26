from datetime import timedelta
from decimal import Decimal

import pytest
from django.contrib.auth.models import Permission
from django.core.management import CommandError, call_command
from django.utils import timezone

from inventario.models import Producto
from ventas.models import Cliente, Venta

CLIENTES = "/api/clientes/"
VENTAS = "/api/ventas/"
RESUMEN = "/api/reportes/resumen/"


def datos(producto, cantidad=2, **extra):
    return {"detalles": [{"producto": producto.pk, "cantidad": cantidad}], **extra}


@pytest.mark.parametrize("ruta", [CLIENTES, VENTAS, RESUMEN])
def test_exige_iniciar_sesion(cliente, db, ruta):
    assert cliente().get(ruta).status_code == 403


def test_vendedor_registra_una_venta(cliente, vendedor, producto, comprador):
    respuesta = cliente(vendedor).post(VENTAS, datos(producto, cliente=comprador.pk), format="json")

    assert respuesta.status_code == 201
    assert respuesta.data["total"] == "196.65"
    assert respuesta.data["cliente_nombre"] == "María Ejemplo"
    assert respuesta.data["usuario"] == "vendedor"


def test_sin_cliente_es_consumidor_final(cliente, vendedor, producto):
    respuesta = cliente(vendedor).post(VENTAS, datos(producto), format="json")
    assert respuesta.data["cliente_nombre"] == "Consumidor final"


def test_el_precio_no_lo_decide_quien_llama(cliente, vendedor, producto):
    cuerpo = datos(producto, total="1.00")
    cuerpo["detalles"][0]["precio_unitario"] = "0.01"
    assert cliente(vendedor).post(VENTAS, cuerpo, format="json").data["total"] == "196.65"


@pytest.mark.parametrize("cuerpo", [{"detalles": []}, {}])
def test_rechaza_una_venta_sin_productos(cliente, vendedor, cuerpo):
    assert cliente(vendedor).post(VENTAS, cuerpo, format="json").status_code == 400


def test_stock_insuficiente_devuelve_400(cliente, vendedor, producto):
    respuesta = cliente(vendedor).post(VENTAS, datos(producto, 11), format="json")
    assert respuesta.status_code == 400
    assert "Stock insuficiente" in str(respuesta.data["detail"])


def test_vender_y_anular_son_permisos_distintos(cliente, usuario, vendedor, producto):
    assert cliente(usuario).post(VENTAS, datos(producto), format="json").status_code == 403
    pk = cliente(vendedor).post(VENTAS, datos(producto), format="json").data["id"]
    anular = f"{VENTAS}{pk}/anular/"
    assert cliente(vendedor).post(anular).status_code == 403

    usuario.user_permissions.add(Permission.objects.get(codename="anular_venta"))
    api = cliente(type(usuario).objects.get(pk=usuario.pk))
    assert api.post(anular).data["estado"] == "anulada"
    assert api.post(anular).status_code == 400
    producto.refresh_from_db()
    assert producto.stock == 10


@pytest.mark.parametrize("metodo", ["put", "patch", "delete"])
def test_las_ventas_son_inmutables(cliente, admin, producto, metodo):
    api = cliente(admin)
    pk = api.post(VENTAS, datos(producto), format="json").data["id"]
    assert getattr(api, metodo)(f"{VENTAS}{pk}/").status_code == 405


def test_valida_la_identificacion_y_no_la_repite(cliente, admin, comprador):
    api = cliente(admin)
    invalida = {"nombre": "X", "identificacion": "1710034064"}
    repetida = {"nombre": "X", "identificacion": comprador.identificacion}
    assert "identificacion" in api.post(CLIENTES, invalida).data
    assert "identificacion" in api.post(CLIENTES, repetida).data


def test_no_se_borra_un_cliente_con_ventas(cliente, admin, producto, comprador):
    api = cliente(admin)
    api.post(VENTAS, datos(producto, cliente=comprador.pk), format="json")
    assert api.delete(f"{CLIENTES}{comprador.pk}/").status_code == 409
    assert Cliente.objects.exists()


def test_resumen_ignora_anuladas_y_ventas_fuera_del_periodo(cliente, admin, producto):
    api = cliente(admin)
    ids = [api.post(VENTAS, datos(producto, 1), format="json").data["id"] for _ in range(3)]
    api.post(f"{VENTAS}{ids[0]}/anular/")
    Venta.objects.filter(pk=ids[1]).update(creado=timezone.now() - timedelta(days=60))

    resumen = api.get(RESUMEN).data
    assert resumen["ventas"] == 1
    assert Decimal(resumen["total_vendido"]) == Decimal("98.33")
    assert resumen["mas_vendidos"][0]["unidades"] == 1
    assert len(resumen["ventas_por_dia"]) == 1
    assert Decimal(resumen["valor_inventario"]) == Decimal("85.50") * 8


def test_resumen_sin_ventas_y_con_fechas_invalidas(cliente, admin):
    api = cliente(admin)
    assert Decimal(api.get(RESUMEN).data["total_vendido"]) == 0
    assert api.get(RESUMEN, {"desde": "2026-02-01", "hasta": "2026-01-01"}).status_code == 400
    assert api.get(RESUMEN, {"desde": "ayer"}).status_code == 400


def test_cargar_demo_solo_con_base_vacia(db, monkeypatch):
    monkeypatch.delenv("DEMO_PASSWORD", raising=False)
    with pytest.raises(CommandError):
        call_command("cargar_demo")

    monkeypatch.setenv("DEMO_PASSWORD", "clave-ficticia")
    call_command("cargar_demo")
    assert Venta.objects.exists()
    for cliente in Cliente.objects.all():
        cliente.full_clean()
    assert Producto.objects.con_stock_bajo().exists()
    with pytest.raises(CommandError):
        call_command("cargar_demo")


def test_configuracion_informa_el_iva_vigente(cliente, usuario, settings):
    settings.PORCENTAJE_IVA = Decimal("12")
    assert cliente(usuario).get("/api/configuracion/").data == {"porcentaje_iva": "12.00"}

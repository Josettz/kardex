"""Reglas de negocio de las ventas. El stock se mueve siempre a través del inventario."""

from collections import Counter
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.db import transaction

from inventario.models import Movimiento
from inventario.servicios import registrar_movimiento

from .models import DetalleVenta, Venta

CENTAVO = Decimal("0.01")


class VentaInvalida(Exception):
    """La venta incumple una regla de negocio."""


def redondear(valor):
    return valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)


@transaction.atomic
def registrar_venta(*, items, usuario, cliente=None):
    """Crea la venta y descuenta el stock. Si falta stock de un producto, no se guarda nada.

    `items` es una lista de pares (producto_id, cantidad).
    """
    cantidades = Counter()
    for producto_id, cantidad in items:
        if cantidad < 1:
            raise VentaInvalida("La cantidad debe ser mayor que cero.")
        cantidades[producto_id] += cantidad
    if not cantidades:
        raise VentaInvalida("La venta necesita al menos un producto.")

    porcentaje = settings.PORCENTAJE_IVA
    venta = Venta.objects.create(
        cliente=cliente, usuario=usuario, porcentaje_iva=porcentaje, subtotal=0, iva=0, total=0
    )
    detalles = []
    # Siempre en el mismo orden: dos ventas con los mismos productos no se bloquean entre sí.
    for producto_id, cantidad in sorted(cantidades.items()):
        producto = registrar_movimiento(
            producto_id=producto_id,
            tipo=Movimiento.Tipo.SALIDA,
            cantidad=cantidad,
            motivo=f"Venta {venta.pk}",
            usuario=usuario,
        ).producto
        detalles.append(
            DetalleVenta(
                venta=venta,
                producto=producto,
                cantidad=cantidad,
                precio_unitario=producto.precio,
                subtotal=producto.precio * cantidad,
            )
        )
    DetalleVenta.objects.bulk_create(detalles)

    venta.subtotal = sum(detalle.subtotal for detalle in detalles)
    venta.iva = redondear(venta.subtotal * porcentaje / 100)
    venta.total = venta.subtotal + venta.iva
    venta.save(update_fields=["subtotal", "iva", "total"])
    return venta


@transaction.atomic
def anular_venta(*, venta_id, usuario):
    """Devuelve el stock con movimientos de entrada. La venta queda en el historial."""
    venta = Venta.objects.select_for_update().get(pk=venta_id)
    if venta.estado == Venta.Estado.ANULADA:
        raise VentaInvalida("La venta ya está anulada.")

    for detalle in venta.detalles.order_by("producto_id"):
        registrar_movimiento(
            producto_id=detalle.producto_id,
            tipo=Movimiento.Tipo.ENTRADA,
            cantidad=detalle.cantidad,
            motivo=f"Anulación de la venta {venta.pk}",
            usuario=usuario,
        )
    venta.estado = Venta.Estado.ANULADA
    venta.save(update_fields=["estado"])
    return venta

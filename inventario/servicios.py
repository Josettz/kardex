"""Reglas de negocio del inventario. Es el único lugar que modifica el stock."""

from django.db import transaction

from .models import Movimiento, Producto


class MovimientoInvalido(Exception):
    """El movimiento incumple una regla de negocio."""


class StockInsuficiente(MovimientoInvalido):
    pass


@transaction.atomic
def registrar_movimiento(*, producto_id, tipo, cantidad, motivo, usuario):
    """Registra una entrada o salida y actualiza el stock en la misma transacción.

    Bloquea la fila del producto para que dos salidas simultáneas no vendan la misma unidad.
    """
    if tipo not in Movimiento.Tipo.values:
        raise MovimientoInvalido(f"Tipo de movimiento desconocido: {tipo}.")
    if cantidad < 1:
        raise MovimientoInvalido("La cantidad debe ser mayor que cero.")

    producto = Producto.objects.select_for_update().get(pk=producto_id)
    if not producto.activo:
        raise MovimientoInvalido(f"El producto {producto.sku} está inactivo.")

    if tipo == Movimiento.Tipo.SALIDA:
        if cantidad > producto.stock:
            raise StockInsuficiente(
                f"Stock insuficiente de {producto.sku}: hay {producto.stock}, se piden {cantidad}."
            )
        producto.stock -= cantidad
    else:
        producto.stock += cantidad

    producto.save(update_fields=["stock"])
    return Movimiento.objects.create(
        producto=producto,
        tipo=tipo,
        cantidad=cantidad,
        saldo=producto.stock,
        motivo=motivo,
        usuario=usuario,
    )

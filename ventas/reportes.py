"""Consultas de solo lectura para el panel."""

from decimal import Decimal

from django.db.models import Count, DecimalField, F, Sum
from django.db.models.functions import Coalesce, TruncDate

from inventario.models import Producto

from .models import DetalleVenta, Venta

CERO = Decimal("0.00")


def resumen(desde, hasta):
    """Ventas emitidas entre dos fechas (incluidas) y estado actual del inventario."""
    ventas = Venta.objects.filter(
        estado=Venta.Estado.EMITIDA, creado__date__gte=desde, creado__date__lte=hasta
    )
    totales = ventas.aggregate(cantidad=Count("id"), total=Coalesce(Sum("total"), CERO))
    por_dia = (
        ventas.annotate(fecha=TruncDate("creado"))
        .values("fecha")
        .annotate(total=Sum("total"))
        .order_by("fecha")
    )
    mas_vendidos = (
        DetalleVenta.objects.filter(venta__in=ventas)
        .values("producto_id", nombre=F("producto__nombre"))
        .annotate(unidades=Sum("cantidad"), importe=Sum("subtotal"))
        .order_by("-unidades", "nombre")[:5]
    )
    valor = Producto.objects.filter(activo=True).aggregate(
        valor=Coalesce(
            Sum(F("precio") * F("stock"), output_field=DecimalField(max_digits=14)), CERO
        )
    )["valor"]
    return {
        "desde": desde,
        "hasta": hasta,
        "ventas": totales["cantidad"],
        "total_vendido": totales["total"],
        "valor_inventario": valor,
        "productos_stock_bajo": Producto.objects.con_stock_bajo().count(),
        "ventas_por_dia": list(por_dia),
        "mas_vendidos": list(mas_vendidos),
    }

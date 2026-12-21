from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "categoría"

    def __str__(self):
        return self.nombre


class ProductoQuerySet(models.QuerySet):
    def con_stock_bajo(self):
        return self.filter(activo=True, stock__lte=F("stock_minimo"))


class Producto(models.Model):
    sku = models.CharField("SKU", max_length=30, unique=True)
    nombre = models.CharField(max_length=150)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="productos")
    precio = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0"))]
    )
    # Saldo guardado para leerlo rápido. Solo lo cambia servicios.registrar_movimiento.
    stock = models.PositiveIntegerField(default=0, editable=False)
    stock_minimo = models.PositiveIntegerField("stock mínimo", default=0)
    activo = models.BooleanField(default=True)

    objects = ProductoQuerySet.as_manager()

    class Meta:
        ordering = ["nombre", "id"]
        constraints = [
            models.CheckConstraint(condition=Q(precio__gte=0), name="producto_precio_no_negativo"),
        ]

    def __str__(self):
        return f"{self.sku} · {self.nombre}"


class Movimiento(models.Model):
    """Línea del kardex. No se edita ni se borra: un error se corrige con otro movimiento."""

    class Tipo(models.TextChoices):
        ENTRADA = "entrada", "Entrada"
        SALIDA = "salida", "Salida"

    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="movimientos")
    tipo = models.CharField(max_length=10, choices=Tipo)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    saldo = models.PositiveIntegerField(help_text="Stock del producto tras el movimiento.")
    motivo = models.CharField(max_length=200)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="movimientos"
    )
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gte=1), name="movimiento_cantidad_positiva"
            ),
        ]

    def __str__(self):
        return f"{self.get_tipo_display()} de {self.cantidad} · {self.producto.sku}"

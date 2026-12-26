from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.db.models.functions import Round

from inventario.models import Producto

from .validadores import validar_identificacion


class Cliente(models.Model):
    nombre = models.CharField(max_length=150)
    # Texto y no número: muchas cédulas empiezan con cero.
    identificacion = models.CharField(
        "cédula o RUC", max_length=13, unique=True, validators=[validar_identificacion]
    )
    correo = models.EmailField(blank=True)
    telefono = models.CharField("teléfono", max_length=20, blank=True)

    class Meta:
        ordering = ["nombre", "id"]

    def __str__(self):
        return self.nombre


class Venta(models.Model):
    """Los importes se guardan: una venta pasada no cambia si luego cambia el precio o el IVA."""

    class Estado(models.TextChoices):
        EMITIDA = "emitida", "Emitida"
        ANULADA = "anulada", "Anulada"

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="ventas",
        null=True,
        blank=True,
        help_text="Vacío significa consumidor final.",
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="ventas"
    )
    estado = models.CharField(max_length=10, choices=Estado, default=Estado.EMITIDA)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    porcentaje_iva = models.DecimalField(max_digits=5, decimal_places=2)
    iva = models.DecimalField(max_digits=12, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    creado = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-id"]
        permissions = [("anular_venta", "Puede anular ventas")]
        constraints = [
            models.CheckConstraint(
                # Round: SQLite suma decimales como números de coma flotante.
                condition=Q(total=Round(F("subtotal") + F("iva"), 2)),
                name="venta_total_cuadra",
            ),
        ]

    def __str__(self):
        return f"Venta {self.pk}"


class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="ventas")
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["id"]
        verbose_name_plural = "detalles de venta"
        constraints = [
            models.UniqueConstraint(fields=["venta", "producto"], name="detalle_producto_unico"),
            models.CheckConstraint(condition=Q(cantidad__gte=1), name="detalle_cantidad_positiva"),
        ]

    def __str__(self):
        return f"{self.cantidad} × {self.producto.sku}"

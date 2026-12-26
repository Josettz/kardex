from rest_framework import serializers

from inventario.models import Producto
from inventario.servicios import MovimientoInvalido

from .models import Cliente, DetalleVenta, Venta
from .servicios import VentaInvalida, registrar_venta


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nombre", "identificacion", "correo", "telefono"]


class DetalleVentaSerializer(serializers.ModelSerializer):
    producto = serializers.PrimaryKeyRelatedField(queryset=Producto.objects.all())
    producto_nombre = serializers.CharField(source="producto.nombre", read_only=True)

    class Meta:
        model = DetalleVenta
        fields = ["producto", "producto_nombre", "cantidad", "precio_unitario", "subtotal"]
        read_only_fields = ["precio_unitario", "subtotal"]


class VentaSerializer(serializers.ModelSerializer):
    detalles = DetalleVentaSerializer(many=True, allow_empty=False)
    cliente_nombre = serializers.CharField(
        source="cliente.nombre", read_only=True, default="Consumidor final"
    )
    usuario = serializers.CharField(source="usuario.username", read_only=True)

    class Meta:
        model = Venta
        fields = [
            "id",
            "cliente",
            "cliente_nombre",
            "usuario",
            "estado",
            "subtotal",
            "porcentaje_iva",
            "iva",
            "total",
            "creado",
            "detalles",
        ]
        read_only_fields = ["estado", "subtotal", "porcentaje_iva", "iva", "total", "creado"]

    def create(self, validated_data):
        items = [(d["producto"].pk, d["cantidad"]) for d in validated_data.pop("detalles")]
        try:
            return registrar_venta(items=items, **validated_data)
        except (MovimientoInvalido, VentaInvalida) as error:
            raise serializers.ValidationError({"detail": str(error)}) from error


class ConfiguracionSerializer(serializers.Serializer):
    porcentaje_iva = serializers.DecimalField(max_digits=5, decimal_places=2)


class VentasDelDiaSerializer(serializers.Serializer):
    fecha = serializers.DateField()
    total = serializers.DecimalField(max_digits=12, decimal_places=2)


class ProductoVendidoSerializer(serializers.Serializer):
    producto_id = serializers.IntegerField()
    nombre = serializers.CharField()
    unidades = serializers.IntegerField()
    importe = serializers.DecimalField(max_digits=12, decimal_places=2)


class PeriodoSerializer(serializers.Serializer):
    desde = serializers.DateField(required=False)
    hasta = serializers.DateField(required=False)


class ResumenSerializer(serializers.Serializer):
    desde = serializers.DateField()
    hasta = serializers.DateField()
    ventas = serializers.IntegerField()
    total_vendido = serializers.DecimalField(max_digits=14, decimal_places=2)
    valor_inventario = serializers.DecimalField(max_digits=14, decimal_places=2)
    productos_stock_bajo = serializers.IntegerField()
    ventas_por_dia = VentasDelDiaSerializer(many=True)
    mas_vendidos = ProductoVendidoSerializer(many=True)

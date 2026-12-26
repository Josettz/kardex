from rest_framework import serializers

from .models import Categoria, Movimiento, Producto
from .servicios import MovimientoInvalido, registrar_movimiento


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nombre"]


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)

    class Meta:
        model = Producto
        fields = [
            "id",
            "sku",
            "nombre",
            "categoria",
            "categoria_nombre",
            "precio",
            "stock",
            "stock_minimo",
            "activo",
        ]
        read_only_fields = ["stock"]


class MovimientoSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source="producto.nombre", read_only=True)
    usuario = serializers.CharField(source="usuario.username", read_only=True)

    class Meta:
        model = Movimiento
        fields = [
            "id",
            "producto",
            "producto_nombre",
            "tipo",
            "cantidad",
            "saldo",
            "motivo",
            "usuario",
            "creado",
        ]
        read_only_fields = ["saldo", "creado"]

    def create(self, validated_data):
        producto = validated_data.pop("producto")
        try:
            return registrar_movimiento(producto_id=producto.pk, **validated_data)
        except MovimientoInvalido as error:
            raise serializers.ValidationError({"detail": str(error)}) from error

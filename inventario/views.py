from django.db.models import ProtectedError
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Categoria, Movimiento, Producto
from .serializers import CategoriaSerializer, MovimientoSerializer, ProductoSerializer


class BorradoProtegidoMixin:
    """Responde 409 en vez de 500 al borrar algo que otros registros necesitan."""

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "No se puede borrar: tiene registros asociados."},
                status=status.HTTP_409_CONFLICT,
            )


class CategoriaViewSet(BorradoProtegidoMixin, viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    pagination_class = None  # Son pocas y la interfaz las muestra todas en una lista.
    search_fields = ["nombre"]


class ProductoViewSet(BorradoProtegidoMixin, viewsets.ModelViewSet):
    queryset = Producto.objects.select_related("categoria")
    serializer_class = ProductoSerializer
    filterset_fields = ["categoria", "activo"]
    search_fields = ["sku", "nombre"]
    ordering_fields = ["nombre", "precio", "stock"]

    @action(detail=False, url_path="stock-bajo")
    def stock_bajo(self, request):
        """Productos activos que llegaron a su stock mínimo."""
        pagina = self.paginate_queryset(self.filter_queryset(self.get_queryset().con_stock_bajo()))
        return self.get_paginated_response(self.get_serializer(pagina, many=True).data)


class MovimientoViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """El kardex solo admite crear y consultar; no hay edición ni borrado."""

    queryset = Movimiento.objects.select_related("producto", "usuario")
    serializer_class = MovimientoSerializer
    filterset_fields = ["producto", "tipo"]
    ordering_fields = ["creado"]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

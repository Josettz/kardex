from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from inventario.servicios import MovimientoInvalido
from inventario.views import BorradoProtegidoMixin

from .models import Cliente, Venta
from .reportes import resumen
from .serializers import (
    ClienteSerializer,
    ConfiguracionSerializer,
    PeriodoSerializer,
    ResumenSerializer,
    VentaSerializer,
)
from .servicios import VentaInvalida, anular_venta


class PuedeAnular(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.has_perm("ventas.anular_venta")


class ClienteViewSet(BorradoProtegidoMixin, viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    search_fields = ["nombre", "identificacion"]


class VentaViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Una venta no se edita ni se borra: se anula y el stock vuelve al inventario."""

    queryset = Venta.objects.select_related("cliente", "usuario").prefetch_related(
        "detalles__producto"
    )
    serializer_class = VentaSerializer
    filterset_fields = ["cliente", "estado"]
    search_fields = ["cliente__nombre", "cliente__identificacion"]
    ordering_fields = ["creado", "total"]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

    @extend_schema(request=None, responses=VentaSerializer)
    @action(detail=True, methods=["post"], permission_classes=[PuedeAnular])
    def anular(self, request, pk=None):
        venta = self.get_object()
        try:
            anular_venta(venta_id=venta.pk, usuario=request.user)
        except (MovimientoInvalido, VentaInvalida) as error:
            raise ValidationError({"detail": str(error)}) from error
        return Response(self.get_serializer(self.get_object()).data)


class ConfiguracionView(APIView):
    """Valores que la interfaz necesita para mostrar un total estimado."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=ConfiguracionSerializer)
    def get(self, request):
        datos = {"porcentaje_iva": settings.PORCENTAJE_IVA}
        return Response(ConfiguracionSerializer(datos).data)


class ResumenView(APIView):
    """Resumen de ventas e inventario. Sin fechas, cubre los últimos 30 días."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(parameters=[PeriodoSerializer], responses=ResumenSerializer)
    def get(self, request):
        periodo = PeriodoSerializer(data=request.query_params)
        periodo.is_valid(raise_exception=True)
        hasta = periodo.validated_data.get("hasta", timezone.localdate())
        desde = periodo.validated_data.get("desde", hasta - timedelta(days=29))
        if desde > hasta:
            raise ValidationError({"desde": "Debe ser anterior o igual a «hasta»."})
        return Response(ResumenSerializer(resumen(desde, hasta)).data)

from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import ClienteViewSet, ConfiguracionView, ResumenView, VentaViewSet

router = DefaultRouter()
router.register("clientes", ClienteViewSet)
router.register("ventas", VentaViewSet)

urlpatterns = [
    path("configuracion/", ConfiguracionView.as_view(), name="configuracion"),
    path("reportes/resumen/", ResumenView.as_view(), name="resumen"),
    *router.urls,
]

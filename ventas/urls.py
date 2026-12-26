from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import ClienteViewSet, ResumenView, VentaViewSet

router = DefaultRouter()
router.register("clientes", ClienteViewSet)
router.register("ventas", VentaViewSet)

urlpatterns = [path("reportes/resumen/", ResumenView.as_view(), name="resumen"), *router.urls]

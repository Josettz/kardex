from rest_framework.routers import DefaultRouter

from .views import CategoriaViewSet, MovimientoViewSet, ProductoViewSet

router = DefaultRouter()
router.register("categorias", CategoriaViewSet)
router.register("productos", ProductoViewSet)
router.register("movimientos", MovimientoViewSet)

urlpatterns = router.urls

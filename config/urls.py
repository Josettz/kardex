from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from cuentas.views import SesionView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("inventario.urls")),
    path("api/", include("ventas.urls")),
    path("api/sesion/", SesionView.as_view(), name="sesion"),
    path("api/auth/", include("rest_framework.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]

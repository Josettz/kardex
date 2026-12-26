from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import RedirectView, TemplateView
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

if settings.FRONTEND.exists():
    # React decide qué página mostrar, así que cualquier otra ruta recibe el mismo HTML.
    interfaz = TemplateView.as_view(template_name="index.html")
    urlpatterns.append(re_path(r"^(?!api/|admin/|static/)", interfaz, name="interfaz"))
else:
    urlpatterns.append(path("", RedirectView.as_view(pattern_name="docs")))

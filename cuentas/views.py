"""Inicio y cierre de sesión para la interfaz web."""

from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView


class CredencialesSerializer(serializers.Serializer):
    usuario = serializers.CharField()
    clave = serializers.CharField(trim_whitespace=False)


class SesionSerializer(serializers.Serializer):
    usuario = serializers.CharField(allow_null=True)
    permisos = serializers.ListField(child=serializers.CharField())


def datos_de_sesion(usuario):
    if not usuario.is_authenticated:
        return {"usuario": None, "permisos": []}
    return {"usuario": usuario.username, "permisos": sorted(usuario.get_all_permissions())}


class LimiteDeIntentos(ScopedRateThrottle):
    """Solo limita el inicio de sesión, no la consulta ni el cierre."""

    def allow_request(self, request, view):
        return request.method != "POST" or super().allow_request(request, view)


# DRF solo exige el token CSRF a usuarios con sesión; aquí se exige también al iniciarla.
@method_decorator(csrf_protect, name="post")
@method_decorator(ensure_csrf_cookie, name="get")
class SesionView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [LimiteDeIntentos]
    throttle_scope = "inicio_sesion"

    @extend_schema(responses=SesionSerializer)
    def get(self, request):
        return Response(datos_de_sesion(request.user))

    @extend_schema(request=CredencialesSerializer, responses=SesionSerializer)
    def post(self, request):
        credenciales = CredencialesSerializer(data=request.data)
        credenciales.is_valid(raise_exception=True)
        usuario = authenticate(
            request,
            username=credenciales.validated_data["usuario"],
            password=credenciales.validated_data["clave"],
        )
        if usuario is None:
            return Response(
                {"detail": "Usuario o contraseña incorrectos."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        login(request, usuario)
        return Response(datos_de_sesion(usuario))

    @extend_schema(responses={204: None})
    def delete(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)

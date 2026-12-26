from django.contrib import admin

from .models import Cliente, DetalleVenta, Venta


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ["nombre", "identificacion", "correo", "telefono"]
    search_fields = ["nombre", "identificacion"]


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    """Solo lectura: las ventas se registran y se anulan a través del servicio."""

    list_display = ["id", "creado", "cliente", "total", "estado", "usuario"]
    list_filter = ["estado"]
    list_select_related = ["cliente", "usuario"]
    inlines = [DetalleVentaInline]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

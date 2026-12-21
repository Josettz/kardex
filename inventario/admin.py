from django.contrib import admin

from .models import Categoria, Movimiento, Producto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    search_fields = ["nombre"]


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ["sku", "nombre", "categoria", "precio", "stock", "stock_minimo", "activo"]
    list_filter = ["activo", "categoria"]
    list_select_related = ["categoria"]
    search_fields = ["sku", "nombre"]
    readonly_fields = ["stock"]


@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    """Solo lectura: el kardex se escribe a través del servicio."""

    list_display = ["creado", "producto", "tipo", "cantidad", "saldo", "usuario"]
    list_filter = ["tipo"]
    list_select_related = ["producto", "usuario"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

"""Datos ficticios para probar la aplicación."""

import os
import random
from datetime import timedelta

from django.contrib.auth.models import Permission, User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from inventario.models import Categoria, Movimiento, Producto
from inventario.servicios import registrar_movimiento
from ventas.models import Cliente, Venta
from ventas.servicios import registrar_venta

PRODUCTOS = [
    ("Llantas", "LLA-001", "Llanta 205/55 R16", "85.50", 60, 8),
    ("Llantas", "LLA-002", "Llanta 185/65 R15", "72.00", 45, 8),
    ("Lubricantes", "ACE-001", "Aceite 10W-40, 1 galón", "24.90", 90, 15),
    ("Lubricantes", "ACE-002", "Aceite 5W-30, 1 galón", "31.75", 40, 30),
    ("Filtros", "FIL-001", "Filtro de aceite", "6.80", 120, 20),
    ("Filtros", "FIL-002", "Filtro de aire", "12.40", 50, 10),
    ("Baterías", "BAT-001", "Batería 12 V 60 Ah", "98.00", 25, 22),
    ("Frenos", "FRE-001", "Pastillas de freno delanteras", "38.60", 35, 6),
]
CLIENTES = [
    ("Taller El Pistón", "1710034065001", "taller@example.com", "0990000001"),
    ("María Ejemplo", "0926687856", "maria@example.com", "0990000002"),
    ("Transportes Demo S. A.", "0990000000001", "compras@example.com", "0990000003"),
]
PERMISOS = [
    "add_categoria",
    "add_cliente",
    "change_cliente",
    "add_movimiento",
    "add_producto",
    "change_producto",
    "add_venta",
    "anular_venta",
]


class Command(BaseCommand):
    help = "Carga productos, clientes y ventas ficticias, y crea el usuario «demo»."

    @transaction.atomic
    def handle(self, *args, **options):
        clave = os.environ.get("DEMO_PASSWORD")
        if not clave:
            raise CommandError("Define DEMO_PASSWORD con la contraseña del usuario «demo».")
        if Producto.objects.exists() or User.objects.filter(username="demo").exists():
            raise CommandError("Ya hay datos: este comando solo se usa con una base vacía.")

        usuario = User.objects.create_user("demo", password=clave)
        usuario.user_permissions.set(Permission.objects.filter(codename__in=PERMISOS))
        clientes = [
            Cliente.objects.create(nombre=n, identificacion=i, correo=c, telefono=t)
            for n, i, c, t in CLIENTES
        ]
        ahora = timezone.now()
        productos = []
        for categoria, sku, nombre, precio, stock, minimo in PRODUCTOS:
            producto = Producto.objects.create(
                categoria=Categoria.objects.get_or_create(nombre=categoria)[0],
                sku=sku,
                nombre=nombre,
                precio=precio,
                stock_minimo=minimo,
            )
            registrar_movimiento(
                producto_id=producto.pk,
                tipo=Movimiento.Tipo.ENTRADA,
                cantidad=stock,
                motivo="Inventario inicial",
                usuario=usuario,
            )
            productos.append(producto)
        Movimiento.objects.update(creado=ahora - timedelta(days=30))

        azar = random.Random(7)  # Semilla fija: siempre genera los mismos datos.
        for dias in range(29, -1, -1):
            for _ in range(azar.randint(0, 2)):
                venta = registrar_venta(
                    items=[(p.pk, azar.randint(1, 2)) for p in azar.sample(productos, 2)],
                    cliente=azar.choice([*clientes, None]),
                    usuario=usuario,
                )
                fecha = ahora - timedelta(days=dias)
                Venta.objects.filter(pk=venta.pk).update(creado=fecha)
                Movimiento.objects.filter(motivo=f"Venta {venta.pk}").update(creado=fecha)
        self.stdout.write(self.style.SUCCESS(f"Listo: {Venta.objects.count()} ventas ficticias."))

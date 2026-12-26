# Kardex

API de control de inventario con historial de movimientos, hecha con Django REST Framework y PostgreSQL.

> **Estado:** en desarrollo. Hoy cubre catálogo e inventario; las ventas y la interfaz web son lo siguiente.

## El problema

En una bodega no basta con saber cuánto hay: hay que saber **por qué** hay esa cantidad. Aquí el stock
no se edita a mano. Solo cambia al registrar una entrada o una salida, y cada movimiento guarda quién
lo hizo, el motivo y el saldo resultante.

## Decisiones técnicas

| Decisión | Por qué |
|---|---|
| Todo cambio de stock pasa por `inventario/servicios.py` | La regla de negocio está en un solo sitio, se use la API u otra vía |
| Transacción con `select_for_update` | Dos salidas simultáneas no pueden vender la misma unidad; hay una prueba con hilos que lo verifica |
| Los movimientos no se editan ni se borran | El historial es auditable: un error se corrige con otro movimiento |
| El saldo se guarda en el producto y en cada movimiento | Leer el stock es inmediato, a cambio de escribir en dos tablas en la misma transacción |
| Restricciones en la base de datos | Protegen los datos aunque falle una validación de la aplicación |

## Cómo ejecutarlo

Con Docker:

```bash
cp .env.example .env
docker compose up --build
docker compose exec web python manage.py createsuperuser
```

- Documentación interactiva: http://localhost:8010/api/docs/
- Administración: http://localhost:8010/admin/

### Producción

Con `DEBUG=false`, la aplicación exige `SECRET_KEY`, redirige a HTTPS y activa HSTS.

| Variable | Por defecto | Uso |
|---|---|---|
| `HSTS_SECONDS` | `3600` | Segundos que el navegador recuerda usar solo HTTPS |
| `HSTS_SUBDOMAINS` | `false` | Extiende HSTS a los subdominios |
| `HSTS_PRELOAD` | `false` | Permite solicitar la lista de precarga de los navegadores |

## API

| Método | Ruta | Descripción |
|---|---|---|
| GET, POST | `/api/categorias/` | Categorías |
| GET, POST | `/api/productos/` | Productos, con búsqueda, filtros y orden |
| GET | `/api/productos/stock-bajo/` | Productos que llegaron a su stock mínimo |
| GET, POST | `/api/movimientos/` | Consultar el historial y registrar entradas o salidas |

Toda la API exige iniciar sesión. Para escribir hacen falta los permisos de Django correspondientes.

## Pruebas

```bash
python -m venv .venv
.venv\Scripts\activate        # Linux o Mac: source .venv/bin/activate
pip install -r requirements-dev.txt
$env:DEBUG = "true"           # Linux o Mac: export DEBUG=true
pytest
```

Sin `DATABASE_URL` se usa SQLite y se omite la prueba de concurrencia. En CI corren todas con PostgreSQL.

## Próximos pasos

- [ ] Clientes y ventas con IVA
- [ ] Interfaz web
- [ ] Reportes y exportación
- [ ] Demo en línea

## Autor

Jose Torres, estudiante de Ingeniería en Software (UNEMI).

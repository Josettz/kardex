# Kardex

Inventario y ventas para un negocio pequeño, con historial de cada movimiento de bodega.
API en Django REST Framework, interfaz en React y base de datos PostgreSQL.

[![CI](https://github.com/Josettz/kardex/actions/workflows/ci.yml/badge.svg)](https://github.com/Josettz/kardex/actions/workflows/ci.yml)

![Panel con las ventas de los últimos 30 días, los productos más vendidos y los que hay que reponer](docs/panel.png)

## Qué hace

- **Inventario:** productos, categorías, aviso de stock mínimo y registro de entradas y salidas.
- **Ventas:** varios productos por venta, IVA configurable y anulación que devuelve el stock.
- **Clientes:** con validación de cédula y RUC de Ecuador.
- **Panel:** ventas por día, productos más vendidos y valor del inventario.
- **Permisos:** consultar, mover stock, vender y anular se autorizan por separado.

| Nueva venta | Historial de ventas |
|---|---|
| ![Formulario de una venta con el cálculo del IVA](docs/venta.png) | ![Lista de ventas con su estado](docs/ventas.png) |

## El problema

En una bodega no basta con saber cuánto hay: hay que saber **por qué** hay esa cantidad. Aquí el stock
no se edita a mano. Solo cambia al registrar una entrada, una salida o una venta, y cada movimiento
guarda quién lo hizo, el motivo y el saldo resultante.

## Decisiones técnicas

| Decisión | Por qué |
|---|---|
| Todo cambio de stock pasa por `inventario/servicios.py` | La regla de negocio está en un solo sitio, se use la API u otra vía |
| Transacción con `select_for_update` | Dos salidas simultáneas no pueden vender la misma unidad; hay una prueba con hilos que lo verifica |
| Los movimientos no se editan ni se borran | El historial es auditable: un error se corrige con otro movimiento |
| El saldo se guarda en el producto y en cada movimiento | Leer el stock es inmediato, a cambio de escribir en dos tablas en la misma transacción |
| Los productos de una venta se bloquean siempre en el mismo orden | Dos ventas con los mismos productos no se quedan esperando la una a la otra (interbloqueo) |
| Cada venta guarda su precio y su porcentaje de IVA | Cambiar un precio o la tarifa no altera las ventas anteriores |
| Las ventas se anulan, no se borran | Queda constancia y el stock vuelve con movimientos nuevos |
| Sesión con cookies en lugar de tokens en el navegador | La interfaz y la API comparten dominio, y JavaScript no puede leer la cookie de sesión |
| Restricciones en la base de datos | Protegen los datos aunque falle una validación de la aplicación |

## Cómo ejecutarlo

Con Docker:

```bash
cp .env.example .env
docker compose up --build
docker compose exec web python manage.py createsuperuser
```

Para probarla con datos ficticios, usa en su lugar `cargar_demo`. Crea el usuario `demo` con la
contraseña de `DEMO_PASSWORD`:

```bash
docker compose exec web python manage.py cargar_demo
```

- Aplicación: http://localhost:8010

- Documentación interactiva: http://localhost:8010/api/docs/
- Administración: http://localhost:8010/admin/

### Producción

Con `DEBUG=false`, la aplicación exige `SECRET_KEY`, redirige a HTTPS y activa HSTS.

| Variable | Por defecto | Uso |
|---|---|---|
| `PORCENTAJE_IVA` | `15` | Tarifa que se aplica a las ventas nuevas |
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
| GET, POST | `/api/clientes/` | Clientes |
| GET, POST | `/api/ventas/` | Consultar y registrar ventas |
| POST | `/api/ventas/{id}/anular/` | Anular una venta y devolver el stock |
| GET | `/api/reportes/resumen/` | Resumen entre las fechas `desde` y `hasta` |

Toda la API exige iniciar sesión. Para escribir hacen falta los permisos de Django correspondientes.

## Pruebas

```bash
python -m venv .venv
.venv\Scripts\activate        # Linux o Mac: source .venv/bin/activate
pip install -r requirements-dev.txt
$env:DEBUG = "true"           # Linux o Mac: export DEBUG=true
pytest
```

Sin `DATABASE_URL` se usa SQLite y se omiten las dos pruebas de concurrencia. En CI corren todas con
PostgreSQL. Las pruebas de la interfaz se ejecutan aparte:

```bash
cd frontend
npm install
npm run lint
npm test
npm run dev      # Desarrollo: usa la API de Django en el puerto 8000
```

## Estructura

| Carpeta | Contenido |
|---|---|
| `inventario/` | Productos y movimientos. `servicios.py` es el único lugar que cambia el stock |
| `ventas/` | Clientes, ventas y reportes |
| `cuentas/` | Inicio y cierre de sesión |
| `frontend/` | Interfaz en React |

## Autor

Jose Torres · [GitHub](https://github.com/Josettz) · [LinkedIn](https://www.linkedin.com/in/jose-antonio-torres-torres-aa3a41181/)

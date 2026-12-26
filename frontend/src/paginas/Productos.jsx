import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api, consulta } from '../api'
import { Campo, Formulario } from '../componentes/Formulario'
import { Tabla } from '../componentes/Tabla'
import { dinero } from '../formato'
import { useSesion } from '../sesion'
import { useApi } from '../useApi'

export default function Productos() {
  const { puede } = useSesion()
  const [parametros, setParametros] = useSearchParams()
  const buscar = parametros.get('buscar') ?? ''
  const [pagina, setPagina] = useState(1)
  const [editando, setEditando] = useState(null)
  const [moviendo, setMoviendo] = useState(null)
  const productos = useApi(consulta('productos/', { search: buscar, page: pagina }))

  const columnas = [
    { titulo: 'SKU', valor: (p) => p.sku },
    {
      titulo: 'Producto',
      valor: (p) => (
        <>
          {p.nombre} {!p.activo && <span className="etiqueta">Inactivo</span>}
        </>
      ),
    },
    { titulo: 'Categoría', valor: (p) => p.categoria_nombre },
    { titulo: 'Precio', numero: true, valor: (p) => dinero(p.precio) },
    {
      titulo: 'Stock',
      numero: true,
      valor: (p) => (
        <span
          className={p.activo && p.stock <= p.stock_minimo ? 'alerta' : undefined}
          title={`Mínimo: ${p.stock_minimo}`}
        >
          {p.stock}
        </span>
      ),
    },
    {
      titulo: 'Acciones',
      valor: (p) => (
        <span className="botones">
          {puede('inventario.add_movimiento') && p.activo && (
            <button type="button" className="texto" onClick={() => setMoviendo(p)}>
              Mover stock
            </button>
          )}
          {puede('inventario.change_producto') && (
            <button type="button" className="texto" onClick={() => setEditando(p)}>
              Editar
            </button>
          )}
        </span>
      ),
    },
  ]

  return (
    <>
      <div className="titulo">
        <h1>Productos</h1>
        {puede('inventario.add_producto') && (
          <button type="button" className="principal" onClick={() => setEditando({})}>
            Nuevo producto
          </button>
        )}
      </div>
      <input
        type="search"
        className="buscar"
        placeholder="Buscar por nombre o SKU"
        aria-label="Buscar productos"
        value={buscar}
        onChange={(e) => {
          setPagina(1)
          setParametros(e.target.value ? { buscar: e.target.value } : {}, { replace: true })
        }}
      />
      <Tabla
        consulta={productos}
        columnas={columnas}
        pagina={pagina}
        alPaginar={setPagina}
        vacio={buscar ? 'Ningún producto coincide con la búsqueda.' : 'Aún no hay productos.'}
      />
      {editando && (
        <FormularioProducto
          producto={editando}
          alGuardar={productos.recargar}
          alCerrar={() => setEditando(null)}
        />
      )}
      {moviendo && (
        <FormularioMovimiento
          producto={moviendo}
          alGuardar={productos.recargar}
          alCerrar={() => setMoviendo(null)}
        />
      )}
    </>
  )
}

function FormularioProducto({ producto, alGuardar, alCerrar }) {
  const { puede } = useSesion()
  const categorias = useApi('categorias/')
  const lista = categorias.datos ?? []

  async function guardar(datos) {
    const { nueva_categoria: nueva, ...campos } = datos
    if (nueva?.trim()) {
      const creada = await api('categorias/', { metodo: 'POST', datos: { nombre: nueva.trim() } })
      campos.categoria = creada.id
    }
    await api(producto.id ? `productos/${producto.id}/` : 'productos/', {
      metodo: producto.id ? 'PATCH' : 'POST',
      datos: { ...campos, activo: datos.activo === 'on' },
    })
    alGuardar()
  }

  return (
    <Formulario
      titulo={producto.id ? 'Editar producto' : 'Nuevo producto'}
      alGuardar={guardar}
      alCerrar={alCerrar}
    >
      <Campo etiqueta="SKU" name="sku" defaultValue={producto.sku} maxLength={30} required />
      <Campo
        etiqueta="Nombre"
        name="nombre"
        defaultValue={producto.nombre}
        maxLength={150}
        required
      />
      <Campo etiqueta="Categoría">
        {/* La clave vuelve a crear la lista cuando llegan las opciones, ya con la correcta. */}
        <select key={lista.length} name="categoria" defaultValue={producto.categoria}>
          {lista.map((c) => (
            <option key={c.id} value={c.id}>
              {c.nombre}
            </option>
          ))}
        </select>
      </Campo>
      {puede('inventario.add_categoria') && (
        <Campo etiqueta="O crea una categoría nueva" name="nueva_categoria" maxLength={80} />
      )}
      <div className="dos">
        <Campo
          etiqueta="Precio sin IVA"
          name="precio"
          type="number"
          min="0"
          step="0.01"
          defaultValue={producto.precio}
          required
        />
        <Campo
          etiqueta="Stock mínimo"
          name="stock_minimo"
          type="number"
          min="0"
          defaultValue={producto.stock_minimo ?? 0}
          required
        />
      </div>
      <label className="casilla">
        <input type="checkbox" name="activo" defaultChecked={producto.activo ?? true} />
        Activo
      </label>
    </Formulario>
  )
}

function FormularioMovimiento({ producto, alGuardar, alCerrar }) {
  async function guardar(datos) {
    await api('movimientos/', { metodo: 'POST', datos: { ...datos, producto: producto.id } })
    alGuardar()
  }

  return (
    <Formulario
      titulo={`Mover stock: ${producto.nombre}`}
      boton="Registrar"
      alGuardar={guardar}
      alCerrar={alCerrar}
    >
      <p>Stock actual: {producto.stock}</p>
      <Campo etiqueta="Tipo">
        <select name="tipo">
          <option value="entrada">Entrada</option>
          <option value="salida">Salida</option>
        </select>
      </Campo>
      <Campo etiqueta="Cantidad" name="cantidad" type="number" min="1" required />
      <Campo
        etiqueta="Motivo"
        name="motivo"
        placeholder="Compra, ajuste de inventario…"
        maxLength={200}
        required
      />
    </Formulario>
  )
}

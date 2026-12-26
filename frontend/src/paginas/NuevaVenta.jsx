import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, consulta } from '../api'
import { Aviso } from '../componentes/Aviso'
import { Campo } from '../componentes/Formulario'
import { calcularTotales, dinero } from '../formato'
import { useApi } from '../useApi'

export default function NuevaVenta() {
  const navegar = useNavigate()
  const [buscar, setBuscar] = useState('')
  const [buscarCliente, setBuscarCliente] = useState('')
  const [cliente, setCliente] = useState(null)
  const [lineas, setLineas] = useState([])
  const [error, setError] = useState(null)
  const [enviando, setEnviando] = useState(false)
  const productos = useApi(consulta('productos/', { search: buscar, activo: true }))
  const clientes = useApi(consulta('clientes/', { search: buscarCliente }))
  const configuracion = useApi('configuracion/')

  if (!configuracion.datos) {
    return configuracion.error ? (
      <Aviso error={configuracion.error} />
    ) : (
      <p className="cargando">Cargando…</p>
    )
  }
  const porcentajeIva = Number(configuracion.datos.porcentaje_iva)
  // Mientras se escribe, la cantidad puede quedar vacía: cuenta como cero.
  const totales = calcularTotales(
    lineas.map((l) => ({ ...l, cantidad: Number(l.cantidad) || 0 })),
    porcentajeIva,
  )

  function agregar(producto) {
    setLineas((actuales) =>
      actuales.some((l) => l.id === producto.id)
        ? actuales.map((l) =>
            l.id === producto.id ? { ...l, cantidad: Number(l.cantidad) + 1 } : l,
          )
        : [...actuales, { ...producto, cantidad: 1 }],
    )
  }

  async function registrar(evento) {
    evento.preventDefault()
    setEnviando(true)
    setError(null)
    try {
      await api('ventas/', {
        metodo: 'POST',
        datos: {
          cliente: cliente?.id ?? null,
          detalles: lineas.map((l) => ({ producto: l.id, cantidad: Number(l.cantidad) })),
        },
      })
      navegar('/ventas')
    } catch (e) {
      setError(e)
      setEnviando(false)
    }
  }

  return (
    <>
      <h1>Nueva venta</h1>
      <div className="venta">
        <section>
          <h2>Productos</h2>
          <input
            type="search"
            className="buscar"
            placeholder="Buscar por nombre o SKU"
            aria-label="Buscar productos"
            value={buscar}
            onChange={(e) => setBuscar(e.target.value)}
          />
          <Aviso error={productos.error} />
          <ul className="lista">
            {productos.datos?.results.map((p) => (
              <li key={p.id}>
                <span>
                  {p.nombre}
                  <small>
                    {dinero(p.precio)} · {p.stock} en stock
                  </small>
                </span>
                <button
                  type="button"
                  disabled={!p.stock}
                  aria-label={`Agregar ${p.nombre}`}
                  onClick={() => agregar(p)}
                >
                  Agregar
                </button>
              </li>
            ))}
          </ul>
        </section>

        <form onSubmit={registrar}>
          <h2>Detalle</h2>
          {cliente ? (
            <p className="elegido">
              {cliente.nombre}
              <button type="button" className="texto" onClick={() => setCliente(null)}>
                Cambiar
              </button>
            </p>
          ) : (
            <>
              <Campo
                etiqueta="Cliente (vacío: consumidor final)"
                type="search"
                placeholder="Nombre, cédula o RUC"
                value={buscarCliente}
                onChange={(e) => setBuscarCliente(e.target.value)}
              />
              {buscarCliente && (
                <ul className="lista opciones">
                  {clientes.datos?.results.slice(0, 5).map((c) => (
                    <li key={c.id}>
                      <button
                        type="button"
                        className="texto"
                        onClick={() => {
                          setCliente(c)
                          setBuscarCliente('')
                        }}
                      >
                        {c.nombre}
                      </button>
                      <small>{c.identificacion}</small>
                    </li>
                  ))}
                </ul>
              )}
            </>
          )}

          {lineas.length ? (
            <ul className="lista">
              {lineas.map((l) => (
                <li key={l.id}>
                  <span>
                    {l.nombre}
                    <small>{dinero(l.precio)}</small>
                  </span>
                  <input
                    type="number"
                    min="1"
                    max={l.stock}
                    required
                    aria-label={`Cantidad de ${l.nombre}`}
                    value={l.cantidad}
                    onChange={(e) =>
                      setLineas(
                        lineas.map((x) => (x.id === l.id ? { ...x, cantidad: e.target.value } : x)),
                      )
                    }
                  />
                  <button
                    type="button"
                    className="texto"
                    aria-label={`Quitar ${l.nombre}`}
                    onClick={() => setLineas(lineas.filter((x) => x.id !== l.id))}
                  >
                    Quitar
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <p className="vacio">Agrega productos para empezar.</p>
          )}

          <dl className="totales">
            <dt>Subtotal</dt>
            <dd>{dinero(totales.subtotal)}</dd>
            <dt>IVA {porcentajeIva} %</dt>
            <dd>{dinero(totales.iva)}</dd>
            <dt>Total</dt>
            <dd>{dinero(totales.total)}</dd>
          </dl>
          <Aviso error={error} />
          <button type="submit" className="principal" disabled={!lineas.length || enviando}>
            Registrar venta
          </button>
        </form>
      </div>
    </>
  )
}

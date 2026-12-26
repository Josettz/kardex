import { Link } from 'react-router-dom'
import { Aviso } from '../componentes/Aviso'
import { GraficoVentas } from '../componentes/GraficoVentas'
import { dinero, rellenarDias } from '../formato'
import { useApi } from '../useApi'

export default function Panel() {
  const resumen = useApi('reportes/resumen/')
  const bajos = useApi('productos/stock-bajo/')
  const error = resumen.error ?? bajos.error
  if (error) return <Aviso error={error} />
  if (!resumen.datos || !bajos.datos) return <p className="cargando">Cargando…</p>

  const r = resumen.datos
  return (
    <>
      <h1>Últimos 30 días</h1>
      <dl className="cifras">
        <div>
          <dt>Total vendido</dt>
          <dd>{dinero(r.total_vendido)}</dd>
        </div>
        <div>
          <dt>Ventas</dt>
          <dd>{r.ventas}</dd>
        </div>
        <div>
          <dt>Valor del inventario</dt>
          <dd>{dinero(r.valor_inventario)}</dd>
        </div>
        <div>
          <dt>Con stock bajo</dt>
          <dd className={r.productos_stock_bajo ? 'alerta' : undefined}>
            {r.productos_stock_bajo}
          </dd>
        </div>
      </dl>

      <section>
        <h2>Ventas por día</h2>
        <GraficoVentas dias={rellenarDias(r.desde, r.hasta, r.ventas_por_dia)} />
      </section>

      <div className="dos">
        <section>
          <h2>Más vendidos</h2>
          {r.mas_vendidos.length ? (
            <ol className="lista">
              {r.mas_vendidos.map((p) => (
                <li key={p.producto_id}>
                  <span>{p.nombre}</span>
                  <strong>{p.unidades} u.</strong>
                </li>
              ))}
            </ol>
          ) : (
            <p className="vacio">Aún no hay ventas en este periodo.</p>
          )}
        </section>
        <section>
          <h2>Por reponer</h2>
          {bajos.datos.results.length ? (
            <ul className="lista">
              {bajos.datos.results.map((p) => (
                <li key={p.id}>
                  <Link to={`/productos?buscar=${encodeURIComponent(p.sku)}`}>{p.nombre}</Link>
                  <strong className="alerta">
                    {p.stock} de {p.stock_minimo}
                  </strong>
                </li>
              ))}
            </ul>
          ) : (
            <p className="vacio">Todos los productos superan su stock mínimo.</p>
          )}
        </section>
      </div>
    </>
  )
}

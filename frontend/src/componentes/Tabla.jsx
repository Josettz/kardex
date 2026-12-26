import { Aviso } from './Aviso'

const POR_PAGINA = 20

/** Tabla de un listado paginado de la API. Cada columna es {titulo, valor, numero}. */
export function Tabla({ consulta, columnas, pagina, alPaginar, vacio }) {
  const { datos, error } = consulta
  if (error) return <Aviso error={error} />
  if (!datos) return <p className="cargando">Cargando…</p>
  if (!datos.results.length) return <p className="vacio">{vacio}</p>

  const paginas = Math.ceil(datos.count / POR_PAGINA)
  return (
    <>
      <div className="tabla">
        <table>
          <thead>
            <tr>
              {columnas.map((c) => (
                <th key={c.titulo} className={c.numero ? 'numero' : undefined} scope="col">
                  {c.titulo}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {datos.results.map((fila) => (
              <tr key={fila.id}>
                {columnas.map((c) => (
                  <td key={c.titulo} className={c.numero ? 'numero' : undefined}>
                    {c.valor(fila)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {paginas > 1 && (
        <div className="paginas">
          <button type="button" disabled={!datos.previous} onClick={() => alPaginar(pagina - 1)}>
            Anterior
          </button>
          <span>
            Página {pagina} de {paginas}
          </span>
          <button type="button" disabled={!datos.next} onClick={() => alPaginar(pagina + 1)}>
            Siguiente
          </button>
        </div>
      )}
    </>
  )
}

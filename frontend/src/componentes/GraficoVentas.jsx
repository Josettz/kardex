import { dia, dinero } from '../formato'

/** Barras por día. La tabla de Ventas ofrece los mismos datos en texto. */
export function GraficoVentas({ dias }) {
  const maximo = Math.max(...dias.map((d) => d.total), 1)
  return (
    <figure className="grafico">
      <div className="barras" role="img" aria-label={`Ventas diarias; máximo ${dinero(maximo)}`}>
        {dias.map((d) => (
          <div key={d.fecha} className="columna" title={`${dia(d.fecha)}: ${dinero(d.total)}`}>
            <div className="relleno" style={{ height: `${(d.total / maximo) * 100}%` }} />
          </div>
        ))}
      </div>
      <figcaption>
        <span>{dia(dias[0].fecha)}</span>
        <span>Máximo: {dinero(maximo)}</span>
        <span>{dia(dias.at(-1).fecha)}</span>
      </figcaption>
    </figure>
  )
}

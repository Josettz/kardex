const moneda = new Intl.NumberFormat('es-EC', { style: 'currency', currency: 'USD' })
const fechaHora = new Intl.DateTimeFormat('es-EC', {
  dateStyle: 'medium',
  timeStyle: 'short',
  hour12: false,
})
const diaCorto = new Intl.DateTimeFormat('es-EC', { day: 'numeric', month: 'short' })

export const dinero = (valor) => moneda.format(Number(valor))
export const momento = (valor) => fechaHora.format(new Date(valor))
/** «2026-01-05» se lee como fecha local; new Date(texto) la tomaría como UTC. */
export const dia = (texto) => diaCorto.format(new Date(`${texto}T00:00:00`))

/** Total estimado en centavos enteros, para no arrastrar errores de coma flotante. */
export function calcularTotales(lineas, porcentajeIva) {
  const subtotal = lineas.reduce(
    (suma, { precio, cantidad }) => suma + Math.round(Number(precio) * 100) * cantidad,
    0,
  )
  const iva = Math.round((subtotal * porcentajeIva) / 100)
  return { subtotal: subtotal / 100, iva: iva / 100, total: (subtotal + iva) / 100 }
}

/** Completa con cero los días sin ventas, para que el gráfico no los oculte. */
export function rellenarDias(desde, hasta, ventas) {
  const porFecha = new Map(ventas.map((v) => [v.fecha, Number(v.total)]))
  const dias = []
  const fin = new Date(`${hasta}T12:00:00Z`)
  for (const d = new Date(`${desde}T12:00:00Z`); d <= fin; d.setUTCDate(d.getUTCDate() + 1)) {
    const fecha = d.toISOString().slice(0, 10)
    dias.push({ fecha, total: porFecha.get(fecha) ?? 0 })
  }
  return dias
}

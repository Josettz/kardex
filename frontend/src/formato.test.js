import { describe, expect, it } from 'vitest'
import { consulta, mensajeDeError } from './api'
import { calcularTotales, rellenarDias } from './formato'

describe('calcularTotales', () => {
  it('coincide con el cálculo del servidor', () => {
    expect(calcularTotales([{ precio: '85.50', cantidad: 2 }], 15)).toEqual({
      subtotal: 171,
      iva: 25.65,
      total: 196.65,
    })
  })

  it('redondea medio centavo hacia arriba', () => {
    expect(calcularTotales([{ precio: '0.10', cantidad: 1 }], 15).iva).toBe(0.02)
  })

  it('da cero sin líneas', () => {
    expect(calcularTotales([], 15).total).toBe(0)
  })
})

it('rellenarDias incluye los días sin ventas y cruza de mes', () => {
  const dias = rellenarDias('2026-01-30', '2026-02-01', [{ fecha: '2026-01-31', total: '9.50' }])
  expect(dias).toEqual([
    { fecha: '2026-01-30', total: 0 },
    { fecha: '2026-01-31', total: 9.5 },
    { fecha: '2026-02-01', total: 0 },
  ])
})

it('mensajeDeError aplana las respuestas de la API', () => {
  expect(mensajeDeError({ detail: 'Sin stock.' })).toBe('Sin stock.')
  expect(mensajeDeError({ detalles: [{ cantidad: ['Muy baja.'] }, {}] })).toBe('Muy baja.')
  expect(mensajeDeError(null)).toBe('')
})

it('consulta omite los filtros vacíos', () => {
  expect(consulta('productos/', { search: '', page: 2, activo: null })).toBe('productos/?page=2')
  expect(consulta('productos/', { search: '' })).toBe('productos/')
})

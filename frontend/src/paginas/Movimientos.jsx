import { useState } from 'react'
import { consulta } from '../api'
import { Tabla } from '../componentes/Tabla'
import { momento } from '../formato'
import { useApi } from '../useApi'

const COLUMNAS = [
  { titulo: 'Fecha', valor: (m) => momento(m.creado) },
  { titulo: 'Producto', valor: (m) => m.producto_nombre },
  {
    titulo: 'Tipo',
    valor: (m) => (
      <span className={`etiqueta ${m.tipo}`}>{m.tipo === 'entrada' ? 'Entrada' : 'Salida'}</span>
    ),
  },
  { titulo: 'Cantidad', numero: true, valor: (m) => m.cantidad },
  { titulo: 'Saldo', numero: true, valor: (m) => m.saldo },
  { titulo: 'Motivo', valor: (m) => m.motivo },
  { titulo: 'Usuario', valor: (m) => m.usuario },
]

export default function Movimientos() {
  const [tipo, setTipo] = useState('')
  const [pagina, setPagina] = useState(1)
  const movimientos = useApi(consulta('movimientos/', { tipo, page: pagina }))

  return (
    <>
      <h1>Movimientos</h1>
      <select
        className="buscar"
        aria-label="Filtrar por tipo"
        value={tipo}
        onChange={(e) => {
          setTipo(e.target.value)
          setPagina(1)
        }}
      >
        <option value="">Entradas y salidas</option>
        <option value="entrada">Solo entradas</option>
        <option value="salida">Solo salidas</option>
      </select>
      <Tabla
        consulta={movimientos}
        columnas={COLUMNAS}
        pagina={pagina}
        alPaginar={setPagina}
        vacio="Aún no hay movimientos."
      />
    </>
  )
}

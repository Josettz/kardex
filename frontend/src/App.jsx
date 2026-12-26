import { useEffect, useMemo, useState } from 'react'
import { NavLink, Navigate, Route, Routes } from 'react-router-dom'
import { api } from './api'
import { Aviso } from './componentes/Aviso'
import Clientes from './paginas/Clientes'
import Ingreso from './paginas/Ingreso'
import Movimientos from './paginas/Movimientos'
import NuevaVenta from './paginas/NuevaVenta'
import Panel from './paginas/Panel'
import Productos from './paginas/Productos'
import Ventas from './paginas/Ventas'
import { SesionContexto } from './sesion'

const ENLACES = [
  ['/', 'Panel'],
  ['/ventas', 'Ventas'],
  ['/productos', 'Productos'],
  ['/movimientos', 'Movimientos'],
  ['/clientes', 'Clientes'],
]

export default function App() {
  const [sesion, setSesion] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    api('sesion/').then(setSesion).catch(setError)
  }, [])

  const contexto = useMemo(
    () => ({ usuario: sesion?.usuario, puede: (p) => sesion?.permisos.includes(p) ?? false }),
    [sesion],
  )

  async function salir() {
    try {
      await api('sesion/', { metodo: 'DELETE' })
      setSesion(await api('sesion/'))
    } catch (e) {
      setError(e)
    }
  }

  if (error && !sesion) return <Aviso error={error} />
  if (!sesion) return <p className="cargando">Cargando…</p>
  if (!sesion.usuario) return <Ingreso alEntrar={setSesion} />

  return (
    <SesionContexto.Provider value={contexto}>
      <header className="barra">
        <span className="marca">Kardex</span>
        <nav aria-label="Principal">
          {ENLACES.map(([ruta, texto]) => (
            <NavLink key={ruta} to={ruta} end={ruta === '/'}>
              {texto}
            </NavLink>
          ))}
        </nav>
        <div className="cuenta">
          <span>{sesion.usuario}</span>
          <button type="button" className="texto" onClick={salir}>
            Salir
          </button>
        </div>
      </header>
      <main>
        <Aviso error={error} />
        <Routes>
          <Route path="/" element={<Panel />} />
          <Route path="/ventas" element={<Ventas />} />
          <Route path="/ventas/nueva" element={<NuevaVenta />} />
          <Route path="/productos" element={<Productos />} />
          <Route path="/movimientos" element={<Movimientos />} />
          <Route path="/clientes" element={<Clientes />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </SesionContexto.Provider>
  )
}

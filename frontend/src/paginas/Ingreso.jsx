import { useState } from 'react'
import { api } from '../api'
import { Aviso } from '../componentes/Aviso'
import { Campo } from '../componentes/Formulario'

export default function Ingreso({ alEntrar }) {
  const [error, setError] = useState(null)
  const [enviando, setEnviando] = useState(false)

  async function entrar(evento) {
    evento.preventDefault()
    setEnviando(true)
    setError(null)
    try {
      const datos = Object.fromEntries(new FormData(evento.target))
      alEntrar(await api('sesion/', { metodo: 'POST', datos }))
    } catch (e) {
      setError(e)
      setEnviando(false)
    }
  }

  return (
    <main className="ingreso">
      <form onSubmit={entrar}>
        <h1>Kardex</h1>
        <p>Inventario y ventas</p>
        <Campo etiqueta="Usuario" name="usuario" autoComplete="username" required autoFocus />
        <Campo
          etiqueta="Contraseña"
          name="clave"
          type="password"
          autoComplete="current-password"
          required
        />
        <Aviso error={error} />
        <button type="submit" className="principal" disabled={enviando}>
          Entrar
        </button>
      </form>
    </main>
  )
}

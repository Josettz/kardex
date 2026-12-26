import { useEffect, useRef, useState } from 'react'
import { Aviso } from './Aviso'

/** Formulario en un <dialog>: el navegador se ocupa del foco y de la tecla Escape. */
export function Formulario({ titulo, boton = 'Guardar', alGuardar, alCerrar, children }) {
  const dialogo = useRef(null)
  const [error, setError] = useState(null)
  const [enviando, setEnviando] = useState(false)

  useEffect(() => {
    dialogo.current.showModal()
  }, [])

  async function enviar(evento) {
    evento.preventDefault()
    setEnviando(true)
    setError(null)
    try {
      await alGuardar(Object.fromEntries(new FormData(evento.target)))
      alCerrar()
    } catch (e) {
      setError(e)
      setEnviando(false)
    }
  }

  return (
    <dialog ref={dialogo} onClose={alCerrar} aria-label={titulo}>
      <form onSubmit={enviar}>
        <h2>{titulo}</h2>
        {children}
        <Aviso error={error} />
        <div className="acciones">
          <button type="button" onClick={() => dialogo.current.close()}>
            Cancelar
          </button>
          <button type="submit" className="principal" disabled={enviando}>
            {boton}
          </button>
        </div>
      </form>
    </dialog>
  )
}

export function Campo({ etiqueta, children, ...atributos }) {
  return (
    <label className="campo">
      {etiqueta}
      {children ?? <input {...atributos} />}
    </label>
  )
}

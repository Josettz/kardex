import { useCallback, useEffect, useState } from 'react'
import { api } from './api'

/** Carga una ruta y la vuelve a pedir cuando cambia o al llamar a `recargar`. */
export function useApi(ruta) {
  const [estado, setEstado] = useState({ datos: null, error: null })
  const [version, setVersion] = useState(0)

  useEffect(() => {
    const control = new AbortController()
    api(ruta, { senal: control.signal })
      .then((datos) => setEstado({ datos, error: null }))
      .catch((error) => {
        if (error.name !== 'AbortError') setEstado({ datos: null, error })
      })
    // Cancela la petición anterior: evita que una respuesta lenta pise a la nueva.
    return () => control.abort()
  }, [ruta, version])

  const recargar = useCallback(() => setVersion((v) => v + 1), [])
  return { ...estado, recargar }
}

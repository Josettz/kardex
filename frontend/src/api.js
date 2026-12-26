/** Cliente de la API: añade el token CSRF y convierte los errores en mensajes legibles. */

function leerCookie(nombre) {
  const cookie = document.cookie.split('; ').find((c) => c.startsWith(`${nombre}=`))
  return cookie ? decodeURIComponent(cookie.slice(nombre.length + 1)) : ''
}

/** DRF responde {detail: "..."} o {campo: ["..."]}; las listas anidadas se aplanan. */
export function mensajeDeError(datos) {
  if (typeof datos === 'string') return datos
  if (Array.isArray(datos)) return datos.map(mensajeDeError).filter(Boolean).join(' ')
  if (datos && typeof datos === 'object') {
    return Object.values(datos).map(mensajeDeError).filter(Boolean).join(' ')
  }
  return ''
}

export class ErrorApi extends Error {
  constructor(estado, datos) {
    super(mensajeDeError(datos) || 'No se pudo completar la operación. Inténtalo de nuevo.')
    this.estado = estado
  }
}

export async function api(ruta, { metodo = 'GET', datos, senal } = {}) {
  const cabeceras = { Accept: 'application/json' }
  if (metodo !== 'GET') cabeceras['X-CSRFToken'] = leerCookie('csrftoken')
  if (datos) cabeceras['Content-Type'] = 'application/json'

  let respuesta
  try {
    respuesta = await fetch(`/api/${ruta}`, {
      method: metodo,
      headers: cabeceras,
      body: datos && JSON.stringify(datos),
      signal: senal,
    })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new ErrorApi(0, 'No hay conexión con el servidor.')
  }
  if (respuesta.status === 204) return null
  const cuerpo = await respuesta.json().catch(() => null)
  if (!respuesta.ok) throw new ErrorApi(respuesta.status, cuerpo)
  return cuerpo
}

export function consulta(ruta, parametros) {
  const limpios = Object.entries(parametros).filter(([, v]) => v !== '' && v != null)
  return limpios.length ? `${ruta}?${new URLSearchParams(limpios)}` : ruta
}

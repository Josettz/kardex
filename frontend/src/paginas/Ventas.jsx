import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api, consulta } from '../api'
import { Formulario } from '../componentes/Formulario'
import { Tabla } from '../componentes/Tabla'
import { dinero, momento } from '../formato'
import { useSesion } from '../sesion'
import { useApi } from '../useApi'

export default function Ventas() {
  const { puede } = useSesion()
  const [estado, setEstado] = useState('')
  const [pagina, setPagina] = useState(1)
  const [anulando, setAnulando] = useState(null)
  const ventas = useApi(consulta('ventas/', { estado, page: pagina }))

  const columnas = [
    { titulo: 'N.º', valor: (v) => v.id },
    { titulo: 'Fecha', valor: (v) => momento(v.creado) },
    { titulo: 'Cliente', valor: (v) => v.cliente_nombre },
    {
      titulo: 'Productos',
      valor: (v) => v.detalles.map((d) => `${d.cantidad} × ${d.producto_nombre}`).join(', '),
    },
    { titulo: 'IVA', numero: true, valor: (v) => dinero(v.iva) },
    { titulo: 'Total', numero: true, valor: (v) => dinero(v.total) },
    {
      titulo: 'Estado',
      valor: (v) =>
        v.estado === 'anulada' ? (
          <span className="etiqueta salida">Anulada</span>
        ) : (
          <span className="etiqueta entrada">Emitida</span>
        ),
    },
    {
      titulo: 'Acciones',
      valor: (v) =>
        v.estado === 'emitida' &&
        puede('ventas.anular_venta') && (
          <button type="button" className="texto" onClick={() => setAnulando(v)}>
            Anular
          </button>
        ),
    },
  ]

  async function anular() {
    await api(`ventas/${anulando.id}/anular/`, { metodo: 'POST' })
    ventas.recargar()
  }

  return (
    <>
      <div className="titulo">
        <h1>Ventas</h1>
        {puede('ventas.add_venta') && (
          <Link className="principal" to="/ventas/nueva">
            Nueva venta
          </Link>
        )}
      </div>
      <select
        className="buscar"
        aria-label="Filtrar por estado"
        value={estado}
        onChange={(e) => {
          setEstado(e.target.value)
          setPagina(1)
        }}
      >
        <option value="">Todas las ventas</option>
        <option value="emitida">Emitidas</option>
        <option value="anulada">Anuladas</option>
      </select>
      <Tabla
        consulta={ventas}
        columnas={columnas}
        pagina={pagina}
        alPaginar={setPagina}
        vacio="No hay ventas para mostrar."
      />
      {anulando && (
        <Formulario
          titulo={`¿Anular la venta ${anulando.id}?`}
          boton="Anular venta"
          alGuardar={anular}
          alCerrar={() => setAnulando(null)}
        >
          <p>
            Los productos volverán al inventario y la venta de {dinero(anulando.total)} quedará en
            el historial como anulada. No se puede deshacer.
          </p>
        </Formulario>
      )}
    </>
  )
}

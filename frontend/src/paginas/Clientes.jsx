import { useState } from 'react'
import { api, consulta } from '../api'
import { Campo, Formulario } from '../componentes/Formulario'
import { Tabla } from '../componentes/Tabla'
import { useSesion } from '../sesion'
import { useApi } from '../useApi'

export default function Clientes() {
  const { puede } = useSesion()
  const [buscar, setBuscar] = useState('')
  const [pagina, setPagina] = useState(1)
  const [editando, setEditando] = useState(null)
  const clientes = useApi(consulta('clientes/', { search: buscar, page: pagina }))

  const columnas = [
    { titulo: 'Nombre', valor: (c) => c.nombre },
    { titulo: 'Cédula o RUC', valor: (c) => c.identificacion },
    { titulo: 'Correo', valor: (c) => c.correo || '—' },
    { titulo: 'Teléfono', valor: (c) => c.telefono || '—' },
    {
      titulo: 'Acciones',
      valor: (c) =>
        puede('ventas.change_cliente') && (
          <button type="button" className="texto" onClick={() => setEditando(c)}>
            Editar
          </button>
        ),
    },
  ]

  async function guardar(datos) {
    await api(editando.id ? `clientes/${editando.id}/` : 'clientes/', {
      metodo: editando.id ? 'PATCH' : 'POST',
      datos,
    })
    clientes.recargar()
  }

  return (
    <>
      <div className="titulo">
        <h1>Clientes</h1>
        {puede('ventas.add_cliente') && (
          <button type="button" className="principal" onClick={() => setEditando({})}>
            Nuevo cliente
          </button>
        )}
      </div>
      <input
        type="search"
        className="buscar"
        placeholder="Buscar por nombre, cédula o RUC"
        aria-label="Buscar clientes"
        value={buscar}
        onChange={(e) => {
          setBuscar(e.target.value)
          setPagina(1)
        }}
      />
      <Tabla
        consulta={clientes}
        columnas={columnas}
        pagina={pagina}
        alPaginar={setPagina}
        vacio={buscar ? 'Ningún cliente coincide con la búsqueda.' : 'Aún no hay clientes.'}
      />
      {editando && (
        <Formulario
          titulo={editando.id ? 'Editar cliente' : 'Nuevo cliente'}
          alGuardar={guardar}
          alCerrar={() => setEditando(null)}
        >
          <Campo
            etiqueta="Nombre"
            name="nombre"
            defaultValue={editando.nombre}
            maxLength={150}
            required
          />
          <Campo
            etiqueta="Cédula o RUC"
            name="identificacion"
            defaultValue={editando.identificacion}
            inputMode="numeric"
            maxLength={13}
            required
          />
          <Campo etiqueta="Correo" name="correo" type="email" defaultValue={editando.correo} />
          <Campo
            etiqueta="Teléfono"
            name="telefono"
            type="tel"
            defaultValue={editando.telefono}
            maxLength={20}
          />
        </Formulario>
      )}
    </>
  )
}

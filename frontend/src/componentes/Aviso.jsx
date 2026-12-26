export function Aviso({ error }) {
  return error ? (
    <p role="alert" className="aviso">
      {error.message}
    </p>
  ) : null
}

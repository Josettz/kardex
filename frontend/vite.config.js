import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig(({ command }) => ({
  plugins: [react()],
  // En producción, Django sirve los archivos compilados desde /static/.
  base: command === 'build' ? '/static/' : '/',
  server: {
    proxy: { '/api': 'http://localhost:8000' },
  },
}))

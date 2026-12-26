import {defineConfig} from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  build: {
    license: {fileName: 'licenses.txt'},
    // Three and Fiber are only fetched as the 3D section approaches the viewport.
    chunkSizeWarningLimit: 1100,
  },
})

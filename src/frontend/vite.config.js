import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

function stripCrossorigin() {
  return {
    name: 'strip-crossorigin',
    transformIndexHtml(html) {
      // Same-origin SPA served by FastAPI/StaticFiles; crossorigin can break module load in some hosts.
      return html.replace(/\s+crossorigin(?:="[^"]*")?/g, '')
    },
  }
}

export default defineConfig({
  plugins: [react(), stripCrossorigin()],
  server: {
    port: 5179,
    proxy: { '/api': { target: process.env.SM_DEV_API || 'http://127.0.0.1:12999', changeOrigin: true, secure: false } },
  },
  build: {
    outDir: 'dist',
    chunkSizeWarningLimit: 1500,
    modulePreload: { polyfill: false },
  },
})

/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'vite'

// Configuration de développement uniquement : ce fichier n'est jamais livré
// au navigateur. Le code de l'application n'utilise que des adresses
// relatives (/api, /health) ; en production, c'est Nginx qui les aiguille
// (ADR 9 : la même image sert sur TEST et en PRODUCTION).
//
// `BACKEND_URL` n'a volontairement PAS le préfixe `VITE_` : Vite exposerait
// sinon la valeur au code du navigateur. Elle permet de viser un autre
// backend (par exemple un conteneur) sans modifier le code.
const backendUrl = process.env.BACKEND_URL ?? 'http://127.0.0.1:8000'

// Pas de réécriture de chemin : `/api/v1/x` arrive tel quel au backend.
const proxy = {
  '/api': { target: backendUrl, changeOrigin: true },
  '/health': { target: backendUrl, changeOrigin: true },
}

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { proxy },
  test: {
    globals: true,
    setupFiles: './src/shared/config/test-setup.ts',
    // Deux projets : `pure/` tourne dans l'environnement `node`, où tout accès
    // au DOM échoue réellement ; `rendered/` tourne dans jsdom.
    projects: [
      {
        extends: true,
        test: {
          name: 'pure',
          environment: 'node',
          include: ['tests/pure/**/*.test.{ts,tsx}'],
          setupFiles: [],
        },
      },
      {
        extends: true,
        test: {
          name: 'rendered',
          environment: 'jsdom',
          include: ['tests/rendered/**/*.test.{ts,tsx}'],
        },
      },
    ],
  },
})

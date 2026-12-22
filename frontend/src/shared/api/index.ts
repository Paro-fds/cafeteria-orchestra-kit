import { joinPath } from '../lib'

// Frontière réseau. Les adresses sont toujours relatives (ADR 9) : en
// développement, le proxy de Vite les redirige ; ailleurs, Nginx.
// Les modules par ressource seront ajoutés par les user stories qui en ont besoin.
export const API_BASE_PATH = '/api'

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(joinPath(API_BASE_PATH, path))
  if (!response.ok) {
    throw new Error(`Requête échouée (${response.status})`)
  }
  return (await response.json()) as T
}

export { checkHealth, HEALTH_PATH, HEALTH_TIMEOUT_MS } from './health'

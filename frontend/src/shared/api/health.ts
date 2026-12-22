// La sonde de santé est à la racine du serveur (/health), pas sous /api :
// elle ne passe donc pas par apiGet. Adresse relative (ADR 9).
export const HEALTH_PATH = '/health'

// Délai d'attente côté interface (confort d'usage, pas un seuil de qualité) :
// une base figée fait pendre la requête, et la page ne doit pas rester en chargement.
export const HEALTH_TIMEOUT_MS = 5000

// Rend true seulement si /health répond 200. Ne lève jamais d'erreur :
// code non-200, erreur réseau et délai dépassé donnent tous false.
export async function checkHealth(timeoutMs: number = HEALTH_TIMEOUT_MS): Promise<boolean> {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  try {
    const response = await fetch(HEALTH_PATH, { signal: controller.signal })
    return response.status === 200
  } catch {
    return false
  } finally {
    clearTimeout(timer)
  }
}

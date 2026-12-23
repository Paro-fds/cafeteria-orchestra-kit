import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { act } from 'react'
import { HomePage } from '../../src/pages/home'
import { HEALTH_TIMEOUT_MS } from '../../src/shared/api'

function renderPage() {
  const client = new QueryClient()
  return render(
    <QueryClientProvider client={client}>
      <HomePage />
    </QueryClientProvider>,
  )
}

describe('HomePage', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.useRealTimers()
  })

  it('affiche un seul titre au nom de la plateforme', () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 200 })))
    renderPage()
    const headings = screen.getAllByRole('heading', { level: 1 })
    expect(headings).toHaveLength(1)
    expect(headings[0]).toHaveTextContent('Plateforme de Cafétéria Fédérée')
  })

  it('affiche « API disponible » quand /health répond 200', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 200 })))
    renderPage()
    expect(await screen.findByText(/API disponible/)).toBeInTheDocument()
    expect(screen.getByRole('status')).toHaveTextContent('API disponible')
  })

  it('affiche « API indisponible » quand /health répond 503', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 503 })))
    renderPage()
    expect(await screen.findByText(/API indisponible/)).toBeInTheDocument()
  })

  it('affiche « API indisponible » sur erreur réseau', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    renderPage()
    expect(await screen.findByText(/API indisponible/)).toBeInTheDocument()
  })

  it('affiche « API indisponible » quand /health ne répond jamais (délai dépassé)', async () => {
    vi.useFakeTimers()
    vi.stubGlobal(
      'fetch',
      vi.fn((_url: string, init: RequestInit) => {
        return new Promise((_resolve, reject) => {
          init.signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')))
        })
      }),
    )
    renderPage()
    expect(screen.getByRole('status')).toHaveTextContent('Vérification')
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HEALTH_TIMEOUT_MS + 100)
    })
    expect(screen.getByRole('status')).toHaveTextContent('API indisponible')
  })
})

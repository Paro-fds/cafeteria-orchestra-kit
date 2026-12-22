import { checkHealth } from '../../../src/shared/api'

describe('checkHealth', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.useRealTimers()
  })

  it('appelle exactement /health, adresse relative', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response('', { status: 200 }))
    vi.stubGlobal('fetch', fetchMock)
    await checkHealth()
    expect(fetchMock.mock.calls[0][0]).toBe('/health')
  })

  it('rend true sur 200', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 200 })))
    await expect(checkHealth()).resolves.toBe(true)
  })

  it('rend false sur 503', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 503 })))
    await expect(checkHealth()).resolves.toBe(false)
  })

  it('rend false sur erreur réseau', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    await expect(checkHealth()).resolves.toBe(false)
  })

  it('rend false quand le délai est dépassé (requête qui pend)', async () => {
    vi.useFakeTimers()
    vi.stubGlobal(
      'fetch',
      vi.fn((_url: string, init: RequestInit) => {
        return new Promise((_resolve, reject) => {
          init.signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')))
        })
      }),
    )
    const result = checkHealth(1000)
    await vi.advanceTimersByTimeAsync(1000)
    await expect(result).resolves.toBe(false)
  })
})

import { API_BASE_PATH, apiGet } from '../../../src/shared/api'

describe('apiGet', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('appelle une adresse relative, exactement /api/v1/x', async () => {
    const fetchMock = vi.fn().mockResolvedValue(Response.json({ ok: true }))
    vi.stubGlobal('fetch', fetchMock)
    await apiGet('/v1/x')
    expect(fetchMock).toHaveBeenCalledTimes(1)
    expect(fetchMock.mock.calls[0][0]).toBe('/api/v1/x')
    expect(API_BASE_PATH).toMatch(/^\/(?!\/)/)
  })

  it('rend le JSON de la réponse', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({ ok: true })))
    await expect(apiGet('/v1/x')).resolves.toEqual({ ok: true })
  })

  it('lève une erreur si la réponse n\'est pas ok', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 500 })))
    await expect(apiGet('/v1/x')).rejects.toThrow('500')
  })
})

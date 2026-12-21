import { joinPath } from '../../src/shared/lib'

describe('joinPath', () => {
  it('joint sans doubler les barres obliques', () => {
    expect(joinPath('/api/', '/v1/x')).toBe('/api/v1/x')
  })
})

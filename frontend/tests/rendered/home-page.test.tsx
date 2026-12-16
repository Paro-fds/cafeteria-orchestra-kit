import { render, screen } from '@testing-library/react'
import { HomePage } from '../../src/pages/home'

describe('HomePage', () => {
  it('affiche un seul titre au nom de la plateforme', () => {
    render(<HomePage />)
    expect(
      screen.getByRole('heading', { level: 1, name: 'Plateforme de Cafétéria Fédérée' }),
    ).toBeInTheDocument()
  })
})

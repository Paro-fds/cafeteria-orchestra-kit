import { render, screen } from '@testing-library/react'
import { HomePage } from '../../src/pages/home'

describe('HomePage', () => {
  it('affiche un seul titre au nom de la plateforme', () => {
    render(<HomePage />)
    const headings = screen.getAllByRole('heading', { level: 1 })
    expect(headings).toHaveLength(1)
    expect(headings[0]).toHaveTextContent('Plateforme de Cafétéria Fédérée')
  })
})

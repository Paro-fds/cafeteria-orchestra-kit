import { readdirSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

// `pure/` et `rendered/` se séparent sur un fait vérifiable : le test
// rend-il quelque chose ? Ce fichier s'exclut lui-même, car ses assertions
// contiennent les chaînes qu'il interdit. Le dossier vient de
// `import.meta.url`, pas de `process.cwd()`.
const HERE = dirname(fileURLToPath(import.meta.url))
const FILES = readdirSync(HERE).filter(
  (f) => /\.test\.tsx?$/.test(f) && f !== 'no-dom.test.ts',
)

describe('les tests de pure/ ne touchent aucun DOM', () => {
  it('trouve les fichiers qu\'il doit surveiller', () => {
    expect(FILES.length).toBeGreaterThan(0)
  })

  it.each(FILES)('%s n\'importe aucune bibliothèque de rendu', (file) => {
    const source = readFileSync(join(HERE, file), 'utf-8')
    expect(source).not.toContain('@testing-library')
    expect(source).not.toContain('from "react"')
    expect(source).not.toContain("from 'react'")
  })
})

import { readdirSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join, relative } from 'node:path'

// `pure/` et `rendered/` se séparent sur un fait vérifiable : le test
// rend-il quelque chose ? Les tests de `pure/` tournent dans l'environnement
// Vitest `node` (voir vite.config.ts), donc tout accès au DOM échoue ; ce
// fichier vérifie en plus les imports, y compris dans les sous-dossiers.
// Il s'exclut lui-même : ses motifs contiennent les chaînes qu'il interdit.
// Le dossier vient de `import.meta.url`, pas de `process.cwd()`.
const HERE = dirname(fileURLToPath(import.meta.url))
const SELF = 'no-dom.test.ts'

function listTests(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name)
    if (entry.isDirectory()) return listTests(path)
    return /\.test\.tsx?$/.test(entry.name) && relative(HERE, path) !== SELF
      ? [relative(HERE, path)]
      : []
  })
}

const FILES = listTests(HERE)

// react, react/..., react-dom, react-dom/..., @testing-library/..., entre
// guillemets simples ou doubles ou accents graves.
const FORBIDDEN = /['"`](react(-dom)?(\/[^'"`]*)?|@testing-library\/[^'"`]*)['"`]/

describe('les tests de pure/ ne touchent aucun DOM', () => {
  it('trouve les fichiers qu\'il doit surveiller', () => {
    expect(FILES.length).toBeGreaterThan(0)
  })

  it.each(FILES)('%s n\'importe aucune bibliothèque de rendu', (file) => {
    const source = readFileSync(join(HERE, file), 'utf-8')
    expect(source).not.toMatch(FORBIDDEN)
  })
})

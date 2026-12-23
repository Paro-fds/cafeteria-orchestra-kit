---
created: 2026-12-16T18:56:32Z
updated: 2026-12-23T21:02:42Z
---

# Frontend — Plateforme de Cafétéria Fédérée

Application React + TypeScript + Vite, organisée en Feature-Sliced Design (`SOLUTION_DESIGN.md` §4 et §5).

## Prérequis

- Node 24 (`.nvmrc`, `engines` : `^24.11.0`) et le npm qu'il fournit (ADR 14). Avec nvm : `nvm use`.
- Un backend joignable pour que les appels à `/api` et `/health` aboutissent (facultatif pour afficher la page d'accueil).

## Démarrage

```bash
npm ci
npm run dev
```

La page s'ouvre sur http://localhost:5173/.

## Scripts

| Commande | Rôle |
|---|---|
| `npm run dev` | Serveur de développement Vite |
| `npm run build` | Vérification TypeScript (code et tests) puis build de production dans `dist/` |
| `npm test` | Tests Vitest (`tests/pure/` et `tests/rendered/`) |
| `npm run lint` | Linter de code (oxlint) |
| `npm run lint:arch` | Linter d'architecture (Steiger) : respect des couches FSD |
| `npm run preview` | Sert le build de production |

## Proxy de développement

Le code n'utilise que des adresses relatives (`/api/...`, `/health`), pour que la même image serve sur TEST et en PRODUCTION (ADR 9). En développement, `vite.config.ts` redirige `/api` et `/health` vers `http://127.0.0.1:8000`, sans réécrire les chemins : `/api/v1/x` arrive tel quel au backend.

Pour viser un autre backend (un conteneur, par exemple), définir `BACKEND_URL` (volontairement sans préfixe `VITE_`, pour ne pas l'exposer au navigateur) :

```bash
BACKEND_URL=http://127.0.0.1:8001 npm run dev
```

Sous PowerShell : `$env:BACKEND_URL = 'http://127.0.0.1:8001'; npm run dev`.

## Organisation des dossiers

```
src/
  app/      providers, routeur, styles globaux (Tailwind)
  pages/    une slice par écran (home/ pour l'instant)
  shared/   api/ (frontière réseau), config/, lib/, ui/
  main.tsx  seul fichier à la racine de src/ : monte <App />
tests/
  pure/      sans DOM ni React (environnement Vitest `node`, sous-dossiers permis)
  rendered/  tout ce qui rend un composant (jsdom, Testing Library)
```

Un import ne va que vers une couche inférieure (`app` → `pages` → `shared`). Les couches `entities/`, `features/` et `widgets/` sont créées par la première user story qui en a besoin, pas avant.

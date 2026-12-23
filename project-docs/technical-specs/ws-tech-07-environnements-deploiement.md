---
created: 2026-12-23T18:43:19Z
updated: 2026-12-23T21:02:42Z
---

# WS-07 — Environnements & Déploiement : implémentation

> **Où commence cette spécification :** environnement local seulement (Epic 001 : US-012, US-013, US-014, US-015). Comportement : `functional-specs/ws-func-07-environnements-deploiement.md`. Cible des serveurs : `DEPLOYMENT_ARCHITECTURE.md`.

## Compose de développement

- `docker-compose.yml`, trois services : `db` (`postgres:16-alpine`), `backend` et `frontend` (construits depuis `Dockerfile.dev`). Volume nommé pour les données.
- Ports publiés **sur `127.0.0.1` uniquement** : `POSTGRES_PORT` (obligatoire, `:?` avec message), `BACKEND_PORT` (8000 par défaut), `FRONTEND_PORT` (5173 par défaut).
- Variables (`.env.example`, sans secret réel ; `.env` ignoré par Git) : `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_TEST_DB`, `POSTGRES_PORT`, `BACKEND_PORT`, `FRONTEND_PORT`.
- Démarrage ordonné par `depends_on: condition: service_healthy`. Le contrôle de santé de `db` interroge `127.0.0.1` : il ne passe `healthy` qu'après la fin de l'initialisation (création de la base de tests par `infra/postgres/init/01-create-test-db.sh`).
- **Propriétaire :** `infra`. L'agent `dev` ne modifie ni Dockerfile ni Compose, même dans `backend/` ou `frontend/` (E1-6, `.claude/agents/dev.md`).

## Fins de ligne

`.gitattributes` force LF sur `*.sh`, `.githooks/*`, `Dockerfile`, `Dockerfile.*` et `docker-compose.yml` : un script en CRLF échoue dans un conteneur Linux (E1-4). Tout nouveau type de fichier exécuté dans un conteneur s'y ajoute.

## Configuration du backend

- `DATABASE_URL` est **obligatoire** ; aucune valeur par défaut, aucune trace de SQLite (E1-1, ADR 11). Pilote `psycopg` 3 synchrone (ADR 12).
- `/health` ouvre une connexion neuve à chaque appel, avec un délai court ; deux contrôles au plus en parallèle. Charge : une soixantaine d'appelants en boucle sur base figée ralentissent les autres routes d'environ 2 s → limiter le débit dans Nginx avant toute exposition (E1-10, epic-002).

## Contrôle de santé côté frontend

- `/health` n'est pas sous `/api` : il est appelé par `checkHealth` (`frontend/src/shared/api/health.ts`), **hors `apiGet`**, qui préfixe toujours `/api` (E1-7). Un test vérifie l'adresse appelée.
- Délai de 5 s côté interface. `checkHealth` ne lève jamais d'erreur ; si une modification la fait lever, remettre `retry: false` dans la requête TanStack Query est indispensable — le test de délai ne le détecterait pas (E1-13).
- En développement, Vite redirige `/api` et `/health` vers le backend ; l'adresse d'API reste relative (ADR 9).

## Versions d'outils

Node 24 LTS partout : postes, `frontend/Dockerfile.dev` (`node:24-alpine`, avec son npm) et CI. `frontend/.nvmrc` et `engines` (`^24.11.0`) fixent la version ; un seul npm produit donc le lockfile (ADR 14, US-017, constat E1-15).

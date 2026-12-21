---
created: 2026-12-16T18:47:30Z
updated: 2026-12-16T18:54:30Z
---

# PRD — Backend

Le produit, ses utilisateurs et ses user stories sont décrits dans `project-docs/PRD.md` : ce fichier ne les recopie pas. Il délimite seulement le rôle du service `backend/`.

## Rôle

Service FastAPI qui porte les règles métier, les autorisations et l'accès à PostgreSQL (`project-docs/SOLUTION_DESIGN.md` §4). Il expose `/health` à la racine et, plus tard, l'API sous `/api/v1`.

## Périmètre de la US-013

- Un service qui démarre, parle à PostgreSQL 16 et possède ses premiers tests.
- `GET /health` : `200` si la base répond, `503` sinon.
- Alembic relié à PostgreSQL, sans migration.

## Hors périmètre (pour l'instant)

- Tables, comptes, authentification : epic-003.
- `Dockerfile` : US-015.
- Métriques : epic-006.

Détail et critères : `project-docs/execution/epic-001-fondations/US-013.md`.

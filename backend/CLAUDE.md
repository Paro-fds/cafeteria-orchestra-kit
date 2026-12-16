---
created: 2026-12-16T18:47:30Z
updated: 2026-12-16T18:54:30Z
---

# CLAUDE.md — Backend

Règles générales du dépôt : `AGENTS.md`. Ici, seulement ce qui est propre à `backend/`.

## Pile

Python 3.12, FastAPI, SQLAlchemy 2, Alembic, `psycopg` 3 synchrone (URL `postgresql+psycopg://`), `uv`, pytest. Choix et raisons : `project-docs/SOLUTION_DESIGN.md` §5.

## Couches et sens des imports

`entities` ← `dal` ← `bll` ← `api`, avec `core` disponible pour tous. Seule la `dal` importe SQLAlchemy pour accéder à la base ; aucune règle métier dans `api`. Explication : `project-docs/_ARCHITECTURE_EXPLAINED.md` partie 1. Le test `tests/unit/test_architecture.py` fait échouer tout import interdit.

## Conventions

- Modules préfixés par leur couche (`dal_`, `bll_`, `ent_`), nommage : `project-docs/_ARCHITECTURE_EXPLAINED.md` partie 4.
- `/health` est à la racine ; le reste de l'API sous `/api/v1`.
- Instants en UTC.

## Règles de sécurité

- `DATABASE_URL` est obligatoire, sans valeur par défaut.
- Ne jamais afficher ni journaliser une URL de connexion ou un mot de passe.
- Aucun `.env` committé ; modèle dans `.env.example`.
- Les tests utilisent `TEST_DATABASE_URL` (obligatoire) et jamais la base de développement.

## Commandes

Installation, démarrage, tests, Alembic : `backend/README.md`.

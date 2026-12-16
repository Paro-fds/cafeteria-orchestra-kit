---
created: 2026-12-16T18:47:30Z
updated: 2026-12-16T18:54:30Z
---

# Backend — Cafétéria Fédérée

Service FastAPI en quatre couches. Rôle : `PRD.md` ; règles de travail : `CLAUDE.md`.

## Prérequis

- [`uv`](https://docs.astral.sh/uv/) (il installe Python 3.12 lui-même).
- PostgreSQL 16 joignable, avec une base de développement et une base de test (démarrage local : voir la US-012 et le `docker-compose.yml` de la racine).

## Variables d'environnement

Modèle : `.env.example` (copiez-le en `.env` sur votre poste ; ce fichier n'est jamais committé). Vous pouvez aussi exporter les variables dans votre shell.

| Variable | Obligatoire | Rôle |
|---|---|---|
| `DATABASE_URL` | oui, sans valeur par défaut | Base de développement, forme `postgresql+psycopg://utilisateur:motdepasse@hote:port/base`. Un mot de passe avec caractères spéciaux s'écrit encodé (`@` devient `%40`). |
| `TEST_DATABASE_URL` | oui pour `pytest` | Base de TEST, distincte de la précédente (son nom doit contenir `test`). Sans elle, les tests échouent explicitement. |
| `ENVIRONMENT` | non (`development`) | `development` : logs lisibles ; sinon logs JSON. |
| `LOG_LEVEL` | non (`INFO`) | Niveau de journalisation. |

Sans `DATABASE_URL`, l'application refuse de démarrer et nomme la variable manquante.

## Installer et démarrer

Depuis `backend/` :

```bash
uv sync
uv run uvicorn app.main:app --port 8000
```

- `GET /health` : `200` si PostgreSQL répond, `503` sinon (le corps ne contient ni adresse ni mot de passe). Aucun redémarrage du backend n'est nécessaire quand la base revient.
- `GET /docs` : documentation OpenAPI.

## Tests

Avec `TEST_DATABASE_URL` définie :

```bash
uv run pytest
```

Les tests couvrent les deux réponses de `/health` et le sens des imports entre couches.

## Alembic

Aucune migration pour l'instant (la première table vient avec epic-003). Vérifier la connexion :

```bash
uv run alembic current
```

Les migrations futures se créent avec `uv run alembic revision --autogenerate -m "..."` et s'appliquent avec `uv run alembic upgrade head`.

---
created: 2026-12-16T18:47:30Z
updated: 2026-12-16T19:22:44Z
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
| `TEST_DATABASE_URL` | oui pour `pytest` | Base de TEST, distincte de la précédente (son nom doit contenir `test`). Lue dans le shell, sinon dans `.env`. Sans elle, les tests échouent explicitement. |
| `ENVIRONMENT` | non (`development`) | `development` : logs lisibles ; sinon logs JSON. |
| `LOG_LEVEL` | non (`INFO`) | `TRACE`, `DEBUG`, `INFO`, `WARNING`, `ERROR` ou `CRITICAL` (casse indifférente). Une autre valeur empêche le démarrage. |

Sans `DATABASE_URL` (ou avec une URL incomplète), l'application refuse de démarrer et nomme la variable, sans afficher sa valeur. Le shell est prioritaire sur `.env`.

## Installer et démarrer

Depuis `backend/` :

```bash
uv sync
uv run uvicorn app.main:app --port 8000
```

- `GET /health` : `200` si PostgreSQL répond, `503` sinon, y compris si PostgreSQL est figé (réponse en moins de 3 s ; le corps ne contient ni adresse ni mot de passe). Aucun redémarrage du backend n'est nécessaire quand la base revient.
- `GET /docs` : documentation OpenAPI.

## Tests

Avec `TEST_DATABASE_URL` définie (shell ou `.env`) :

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

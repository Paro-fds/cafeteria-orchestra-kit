---
created: 2026-12-23T18:43:19Z
updated: 2026-12-24T14:39:32Z
---

# WS-06 — Qualité & Intégration continue : implémentation

> **Où commence cette spécification :** Epic 001 (US-013, US-014, US-016). Comportement : `functional-specs/ws-func-06-qualite-integration-continue.md`. Étapes et portes du pipeline complet : `PIPELINE.md`.

## Workflow

- Fichier unique : `.github/workflows/ci.yml`, déclenché par `pull_request` vers `develop` et `main` (jamais `pull_request_target`).
- `permissions: contents: read` au niveau du workflow ; aucun job ne les élargit. `persist-credentials: false` sur chaque checkout.
- Chaque `uses:` est épinglé par **SHA complet de commit**, version en commentaire. Mettre à jour une action = changer le SHA, vérifié avec `git ls-remote` sur le tag.
- `concurrency` par branche avec `cancel-in-progress`, `timeout-minutes` sur chaque job.
- Les noms de jobs sont des contrats : ils sont référencés par le ruleset GitHub. **Renommer un job retire silencieusement la porte** tant que le ruleset n'est pas mis à jour.

## Jobs

| Job | Implémentation | Invariant à ne pas casser |
|---|---|---|
| `backend-tests` | `uv` figé (`version:` dans `setup-uv`), Python 3.12, service `postgres:16-alpine@sha256:…`, `uv run pytest -q` | `TEST_DATABASE_URL` pointe sur `127.0.0.1` (pas `localhost`) et sur une base dont le nom contient `test` (`backend/tests/support.py`). Pas de `pytest -l` (fuite du mot de passe) |
| `frontend-checks` | Node 22, `npm ci --ignore-scripts`, `build`, `lint`, `lint:arch`, `test` | Le lockfile doit être accepté par **le npm de Node 22**. Le régénérer avec `npx npm@10 install --package-lock-only` en cas d'écart (E1-15) |
| `pip-audit` | `uv export --frozen --no-hashes --no-emit-project`, puis `uvx pip-audit==<version> -r … --no-deps --disable-pip` | Couvre aussi le groupe dev. Exception : `--ignore-vuln <ID>` + commentaire de raison |
| `npm-audit` | `npm audit --audit-level=high` | Pas d'option d'exception : voir `PIPELINE.md` |
| `gitleaks` | binaire téléchargé à version figée, somme SHA-256 vérifiée par `sha256sum -c`, `gitleaks git --redact --exit-code 1`, checkout `fetch-depth: 0` | Ne pas passer à `gitleaks-action` : elle exige une licence pour les comptes organisation |

Aucun code de sortie n'est masqué (`continue-on-error`, `|| true` ou pipe) : c'est ce qui fait de chaque job une porte.

## Tests d'architecture

- **Backend :** un test échoue si une couche importe une couche interdite (`SOLUTION_DESIGN.md` §4, ADR 8). Il tourne dans `backend-tests`. Règle `api` → `dal` (ADR 13, US-018) : une route n'importe de la `dal` que `app.dal.database.get_db`, qui ouvre la session. Sont refusés depuis `api` : `from app.dal import dal_x`, `from app.dal.dal_x import y`, `import app.dal.dal_x`, les formes relatives (`from ..dal import dal_x`), `engine`, `SessionLocal`, `import app.dal.database` et `from app.dal import database`. Les cas acceptés et refusés sont des tests paramétrés dans `tests/unit/test_architecture.py`.
- **Limite connue du test d'architecture (E3-13) :** le test lit les imports écrits dans le code (analyse statique de l'AST). Un import dynamique, `importlib.import_module(...)` ou `__import__(...)`, lui échappe, et cela vaut pour toutes les couches. La règle arrête un oubli, pas un contournement volontaire : la revue de code reste chargée de refuser un import dynamique entre couches.
- **Tests de `/health` et Windows (E1-16) :** les tests sensibles au délai se connectent à l'adresse IPv4 résolue (`resolve_host_to_ipv4` dans `tests/support.py`), pas au nom de l'hôte : ils passent que `TEST_DATABASE_URL` dise `localhost` ou `127.0.0.1`.
- **Frontend :** Steiger (`npm run lint:arch`) contrôle les couches Feature-Sliced Design ; `tests/pure/` s'exécute sans DOM.

## Protection des branches

Ruleset GitHub sur `develop` et `main` (2026-12-23) : PR obligatoire, 0 approbation exigée, cinq contrôles obligatoires, liste de contournement vide, force push et suppression bloqués. Réglage humain, hors dépôt.

## Limites connues

- Dépendances transitives de `pip-audit` non figées (risque faible accepté).
- Trivy et la construction d'images : epic-002.

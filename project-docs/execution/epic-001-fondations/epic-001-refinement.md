---
created: 2026-12-16T16:09:02Z
updated: 2026-12-23T18:43:35Z
updated: 2026-12-16T20:01:42Z
---

# Affinage — epic-001-fondations

**Objectif :** toute l'équipe peut lancer le projet, et aucune PR cassée ne passe.
**Workstreams :** WS-06 Qualité & Intégration continue, WS-07 Environnements & Déploiement.

> **Statut : clos le 2026-12-23.** Ce fichier reste comme l'histoire de l'Epic ; ses règles en sont sorties (tableau ci-dessous). Clôture : [epic-001-closeout.md](epic-001-closeout.md).

## Où sont allées les règles

| Règle | Document |
|---|---|
| A1 — suivi par fichiers | `PROJECT_WORKFLOW.md` § Suivi du travail, `CLAUDE.md` (déjà) |
| A2, A3 — `uv`, `psycopg` 3 synchrone | `SOLUTION_DESIGN.md` §14, ADR 12 (déjà) |
| A4, E1-5, E1-17 — seuils et exceptions des scans | `PIPELINE.md` §2 ; `ws-func-06`, `ws-tech-06` |
| A5 — ADR 8 et 11 | `SOLUTION_DESIGN.md` §14 (déjà) |
| E1-1 — `DATABASE_URL` obligatoire, pas de SQLite | `ws-tech-07` |
| E1-4 — LF pour les fichiers exécutés en conteneur | `ws-tech-07` |
| E1-6 — Dockerfiles et Compose réservés à `infra` | `.claude/agents/dev.md` (déjà), `ws-tech-07` |
| E1-7, E1-13 — `checkHealth` hors `apiGet`, `retry: false` | `ws-tech-07` |
| `127.0.0.1` plutôt que `localhost` (US-013) | `ws-func-07`, `ws-tech-06`, `ws-tech-07` |
| Pas de `pytest -l` en CI (US-013) | `PIPELINE.md` §2, `ws-tech-06` |
| `/health` inclut PostgreSQL (US-013) | `DEPLOYMENT_ARCHITECTURE.md` §5, `ws-func-07` |
| Preuve locale avec les versions d'outils de la CI (E1-15) | `ORCHESTRATION.md` §4 |
| Points restés ouverts (E1-8 à E1-16) | `epic-001-closeout.md` § Resté ouvert |

## User stories, dans l'ordre de construction

| User story | Titre | Résultat vérifiable | Agent | Dépend de |
|---|---|---|---|---|
| US-012 | Base PostgreSQL locale | Une commande démarre PostgreSQL 16 ; les données survivent à un redémarrage | `infra` | — |
| US-013 | Structure du backend | `/health` répond et signale une base arrêtée ; les tests passent sur PostgreSQL | `dev` | US-012 |
| US-014 | Structure du frontend | Une page d'accueil s'affiche ; build, tests et contrôle d'architecture passent | `dev` | — |
| US-015 | Lancer toute l'application | `docker compose up` démarre base, backend et frontend ; la page affiche l'état de l'API | `infra`, puis `dev` pour la page | US-013, US-014 |
| US-016 | Intégration continue | Une PR correcte passe ; une PR cassée volontairement est bloquée | `pipeline` | US-013, US-014 |

US-014 peut avancer en même temps que US-012 et US-013, avec une autre personne et une autre branche.

**Vérificateurs :** `reviewer` sur les cinq stories ; `secu` sur US-012, US-013, US-015 et US-016.

**Hors de cet Epic :** comptes, menus, commandes, Nginx, HTTPS et déploiement.

## Constats

| # | Constat | Conséquence | Statut |
|---|---|---|---|
| E1-1 | Les gabarits backend du kit utilisent SQLite par défaut | US-013 retire cette valeur par défaut : `DATABASE_URL` devient obligatoire et pointe vers PostgreSQL | Traité (US-013) |
| E1-2 | Aucun modèle de données n'existe avant epic-003 | `PLAN.md` prévoyait une « première migration » ici. US-013 vérifie seulement qu'Alembic atteint PostgreSQL ; la première table vient avec epic-003 | `PLAN.md` corrigé |
| E1-3 | Le skill backend exige `PRD.md`, `CLAUDE.md` et `README.md` dans `backend/` | US-013 crée trois fichiers courts, qui renvoient vers `project-docs/` au lieu de le recopier | Traité (US-013) |
| E1-4 | Sous Windows, Git convertit les fins de ligne en CRLF ; un script shell en CRLF échoue dans un conteneur Linux | US-012 ajoute un `.gitattributes` qui garde les scripts et Dockerfiles en LF | Traité |
| E1-5 | `pip-audit` ne filtre pas par gravité | Toute vulnérabilité connue bloque la PR ; une exception se fait par identifiant, avec sa raison écrite | Traité (US-016) |
| E1-6 | L'agent `dev` n'a pas le droit de modifier les Dockerfiles ni Compose | Ils sont confiés à `infra`, même dans `backend/` et `frontend/` | Pris en compte |
| E1-7 | `apiGet` (US-014) ajoute toujours `/api` ; `/health` n'est pas sous `/api` | US-015 prévoit un appel distinct pour `/health`, et un test qui vérifie l'adresse appelée. Sinon la page afficherait « API indisponible » à tort | Traité (US-015) |
| E1-8 | Le modèle `no-dom.test.ts` du skill `scaffold-frontend-app` laisse passer `react-dom`, l'accès au DOM et les sous-dossiers | Corrigé dans `frontend/` : `tests/pure/` s'exécute sans DOM. Le skill reste à corriger | À valider par l'équipe |
| E1-9 | Une route (`api`) peut appeler la `dal` sans passer par la `bll`, où vivent les autorisations. Les documents ne tranchent pas et le test d'architecture l'accepte | L'équipe décide avant epic-003 ; si c'est interdit, décider aussi où s'ouvre la session de base. La règle ira dans `SOLUTION_DESIGN.md` | À décider |
| E1-10 | Base figée, une soixantaine d'appelants en boucle sur `/health` ralentissent les autres routes synchrones d'environ 2 s | Limiter le débit dans Nginx avant toute exposition publique (epic-002) | À traiter |
| E1-11 | Les images de développement sont épinglées par tag (`python:3.12-slim`, `node:22-alpine`), pas par digest (`secu`, US-015) | Construction non reproductible à l'octet près. Épingler par `@sha256:` avec US-016 ou epic-002. US-016 épingle le service PostgreSQL de la CI par digest ; Compose et les Dockerfiles restent à faire (`infra`) | À décider (epic-002) |
| E1-12 | Compose construit `DATABASE_URL` avec le mot de passe en clair, visible dans `docker compose config` et `docker inspect` (`secu`, US-015) | Acceptable en local ; ce mécanisme ne doit pas servir hors développement (epic-002 : secrets) | À traiter (epic-002) |
| E1-13 | `checkHealth` ne lève jamais d'erreur : `retry` de TanStack Query n'a donc aucun effet sur l'état de l'API (US-015) | Si une modification la fait lever, remettre `retry: false` reste indispensable : le test de page sur le délai ne le détecterait pas | Pris en compte |
| E1-15 | npm 10 (Node 22, la CI) et npm 11 (Node 24, postes locaux) ne produisent pas le même `package-lock.json` : un peer optionnel `typescript@^5` de `tsconfck` fait échouer `npm ci` sous npm 10 (US-016) | Le lock est régénéré avec npm 10. Pour éviter que cela revienne : fixer npm (`packageManager`) ou aligner Node entre CI et postes. Décision d'équipe | À décider |
| E1-16 | Sous Windows, `localhost` fait échouer deux tests de `/health` sensibles au délai (résolution de nom), `127.0.0.1` passe (US-016) | La CI utilise `127.0.0.1`. Rendre ces tests indépendants de la résolution (`dev`) | À traiter |
| E1-17 | `npm audit` n'a pas d'option d'exception ; uv est figé à 0.13.16 ; les dépendances de pip-audit ne sont pas figées (`secu`, US-016) | Consigné dans `PIPELINE.md` §2 : une exception npm passe par la mise à jour, sinon par un ADR | Pris en compte |
| E1-14 | `HomePage.tsx` utilise des identifiants en français (`contenu`, `classe`), contre la convention d'`AGENTS.md` §4 | Renommer (`content`, `className`) à la prochaine modification de la page ; plafond de passages atteint sur US-015 | À traiter |

## Décisions prises le 2026-12-16

| # | Question | Décision |
|---|---|---|
| A1 | Suivre le travail dans des fichiers ou dans des issues GitHub ? | Fichiers : un seul endroit à tenir à jour |
| A2 | `uv` ou `pip` pour Python ? | `uv` : il verrouille les versions et installe Python 3.12 lui-même. Le cahier Ops montre `pip`, à titre d'exemple |
| A3 | Quel pilote PostgreSQL ? | `psycopg` 3, en mode synchrone : plus simple à écrire et à tester |
| A4 | À partir de quelle gravité `npm audit` bloque-t-il ? | `high` |
| A5 | Accepte-t-on l'architecture du kit (ADR 8) et PostgreSQL dès le départ (ADR 11) ? | Oui |

## Prérequis humains

- Docker Desktop installé et **démarré**, Node.js 22 ou plus, et `uv`, sur chaque poste.
- Branche `develop` créée avant la première session `/orchestrer`.
- Après US-016 : rendre les contrôles de la CI obligatoires dans GitHub.

---
created: 2026-12-23T18:43:19Z
updated: 2026-12-23T18:43:35Z
---

# Clôture de l'Epic 001 — Fondations

**Workstreams :** WS-06 Qualité & Intégration continue, WS-07 Environnements & Déploiement
**Statut :** ✅ Terminé — clos le 2026-12-23
**Objectif :** toute l'équipe peut lancer le projet, et aucune PR cassée ne passe.

Registre figé de ce que cet Epic a livré. Le détail, user story par user story, vit dans `project-docs/execution/EPIC_EXECUTION.md` et dans le fichier de chacune — non dupliqué ici. Le comportement et l'implémentation, consolidés sur les cinq user stories, sont extraits vers :

- `project-docs/functional-specs/ws-func-06-qualite-integration-continue.md` et `project-docs/technical-specs/ws-tech-06-qualite-integration-continue.md` ;
- `project-docs/functional-specs/ws-func-07-environnements-deploiement.md` et `project-docs/technical-specs/ws-tech-07-environnements-deploiement.md` (environnement local seulement : TEST et PRODUCTION viennent avec epic-002 et epic-007).

## User stories livrées

| User story | Titre | Spec |
|---|---|---|
| US-012 | Base PostgreSQL locale | [US-012.md](US-012.md) |
| US-013 | Structure du backend | [US-013.md](US-013.md) |
| US-014 | Structure du frontend | [US-014.md](US-014.md) |
| US-015 | Lancer toute l'application | [US-015.md](US-015.md) |
| US-016 | Intégration continue | [US-016.md](US-016.md) |

Les cinq user stories sont ✅ Terminé. **Écart consigné :** US-012 est passée à Terminé à la demande de l'équipe (2026-12-16) avec deux cases de sa définition du terminé non cochées (démarrage par une autre personne avec le seul `README.md`, approbation de la PR). US-015 a depuis prouvé le démarrage par chaque membre, ce qui couvre le premier point ; le second ne s'appliquait pas encore (aucune protection de branche avant le 2026-12-23).

## Ce que l'Epic a livré, au-delà des stories

- Structures `backend/` (quatre couches, ADR 8) et `frontend/` (Feature-Sliced Design), chacune avec son test d'architecture.
- Environnement local : `docker compose up` démarre base, backend et frontend, liés à `127.0.0.1`.
- CI sur chaque PR vers `develop` et `main` (5 jobs), rendue obligatoire par un ruleset GitHub le 2026-12-23. Preuves : run vert 51144560656, run rouge 51144568329, fusion `BLOCKED` 51404489672.
- Trois skills du kit adaptés en route (SQLite retiré, documents courts dans `backend/`, `no-dom` corrigé dans `frontend/`).

## Resté ouvert, par décision

Ces points sortent du fichier d'affinage vers le document ou l'Epic qui les traitera ; aucun ne bloque un critère de cet Epic.

| Constat | Sujet | Va vers |
|---|---|---|
| E1-8 | Le modèle `no-dom.test.ts` du skill `scaffold-frontend-app` reste faible | Correction du skill, à valider par l'équipe (hors produit) |
| E1-9 | Une route peut-elle appeler la `dal` sans la `bll` ? | Question à porter dans `SOLUTION_DESIGN.md` §15 (proposée Q9), avant epic-003 |
| E1-10 | Limiter le débit de `/health` | epic-002 (Nginx) ; déjà exigé par `DEPLOYMENT_ARCHITECTURE.md` §5 (rate limiting) |
| E1-11 | Images de développement épinglées par tag, pas par digest | epic-002 (`infra`). Fait pour le service PostgreSQL de la CI |
| E1-12 | Mot de passe en clair dans `DATABASE_URL` via Compose | epic-002 (secrets des serveurs) ; acceptable en local |
| E1-14 | Identifiants français dans `HomePage.tsx` | À la prochaine modification de la page (`dev`) |
| E1-15 | npm 10 (CI) et npm 11 (postes, `Dockerfile.dev`) produisent des lockfiles différents | Décision d'équipe : fixer npm (`packageManager`) ou aligner Node. Proposée en Q10 de `SOLUTION_DESIGN.md` §15 |
| E1-16 | Deux tests de `/health` échouent sous Windows avec `localhost` | Story technique `dev`, à planifier |

## Suivi

Le travail de ce projet est suivi sous forme de fichiers (`PROJECT_WORKFLOW.md` § Suivi du travail, `CLAUDE.md`). Les étapes 2 (réconcilier issues et Milestone) et 7 (fermer le Milestone) de la procédure de clôture ont été **sautées, et non oubliées** : il n'existe ni issue ni Milestone GitHub pour cet Epic.

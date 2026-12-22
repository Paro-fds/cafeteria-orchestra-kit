---
created: 2026-11-23T12:00:00Z
updated: 2026-12-22T17:56:06Z
---

# Cafeteria Orchestra Kit

Une **surcouche** au `project-init-kit` du cours de Génie Logiciel : elle ajoute ce qu'il faut pour piloter le projet **Cafétéria Fédérée** avec **plusieurs agents coordonnés par un orchestrateur**, au lieu d'un seul agent qui fait tout.

> Le `project-init-kit` vous a appris à travailler avec **un** agent qui développe.
> Ce kit vous apprend à **diriger une équipe d'agents**, chacun avec un rôle, des droits limités et un contrat de passation — et à faire du **pipeline CI/CD le juge final** de tout ce qu'ils produisent.

## La règle en une phrase

**L'agent écrit, le pipeline vérifie, l'humain décide.**

Aucun agent ne doit recevoir de secret de production, déployer en production ou fusionner une PR. Les permissions de l'outil et les protections GitHub doivent réellement imposer ces limites ; une consigne écrite seule ne les garantit pas.

## Démarrer l'application en local

Prérequis : Docker Desktop démarré et Docker Compose disponible. Cette pile sert au **développement local** uniquement.

1. Copiez `.env.example` vers `.env`, puis remplacez `POSTGRES_PASSWORD` par un mot de passe local :

   ```powershell
   Copy-Item .env.example .env
   ```
2. Démarrez PostgreSQL, le backend et le frontend (le backend attend que la base soit prête) :

   ```sh
   docker compose up
   ```

3. Ouvrez les adresses locales :
   - frontend : `http://127.0.0.1:5173` (il relaie `/api` et `/health` vers le backend) ;
   - backend : `http://127.0.0.1:8000` (par exemple `/health`) ;
   - PostgreSQL : `127.0.0.1:5432`.
4. Arrêtez avec `Ctrl+C`, ou `docker compose down` si les services tournent en arrière-plan.

Les trois ports sont publiés uniquement sur `127.0.0.1` ; `BACKEND_PORT`, `FRONTEND_PORT` et `POSTGRES_PORT` les modifient côté poste. Le code de `backend/` et de `frontend/` est monté dans les conteneurs : une modification est prise en compte sans reconstruire les images (rechargement uvicorn et Vite, avec scrutation des fichiers pour Docker Desktop). Reconstruisez avec `docker compose up --build` après un changement de `pyproject.toml`/`uv.lock` ou de `package.json`/`package-lock.json` ; pour le frontend, supprimez aussi le volume `frontend_node_modules`, sans toucher à `postgres_data` : lancez `docker compose down` (sans `-v`), puis `docker volume ls --filter name=frontend_node_modules` pour lire le nom exact du volume, puis `docker volume rm` suivi de ce nom.

Si le mot de passe contient des caractères spéciaux (`@`, `:`, `/`, `%`…), il apparaît tel quel dans `DATABASE_URL` et la connexion échoue : préférez un mot de passe alphanumérique.

Le volume nommé `postgres_data` conserve les données quand vous arrêtez la pile avec `docker compose down` ; ne lui ajoutez pas `-v` si vous souhaitez les garder (`-v` supprime les données). La base `cafeteria_test` est créée lors de la première initialisation du volume. Pour la recréer après une modification de la configuration initiale, suivez une procédure de réinitialisation approuvée plutôt que de supprimer le volume de données.

## L'installer — après le project-init-kit

```bash
# 1. Le kit de base d'abord (voir son README) — PRD, NFR, PLAN, skills epic/user-story…
cp -r /chemin/vers/project-init-kit/. .
git config core.hooksPath .githooks

# 2. Puis cette surcouche, par-dessus — sans écraser VOTRE README.md
rsync -a --exclude README.md /chemin/vers/cafeteria-orchestra-kit/ .

# 3. Vérifier
ls .claude/agents      # dev.md  infra.md  pipeline.md  reviewer.md  secu.md
ls .claude/skills      # ... + orchestrer  pipeline-stage  infra-change
```

Pas de `rsync` (Windows) : copiez le dossier dans l'Explorateur avec *Afficher les fichiers cachés* activé, puis supprimez le `README.md` du kit.

Puis ajoutez à votre `AGENTS.md` le contenu de `AGENTS.orchestration.md` (≈ 40 lignes) — **c'est ce qui permet au test de reprise de fonctionner**.

## Ce que la surcouche ajoute

```text
.claude/
├── settings.json                   <- permissions Claude Code ; ne remplace pas les protections GitHub
├── agents/                         <- les 5 agents spécialisés (sous-agents Claude Code)
│   ├── dev.md                      <- implémente une US + ses tests (l'agent que vous connaissez déjà)
│   ├── pipeline.md                 <- écrit/modifie .github/workflows/ — le cœur du cours
│   ├── infra.md                    <- Docker, Compose, Nginx, Terraform/Ansible — jamais d'apply
│   ├── secu.md                     <- DevSecOps : secrets, dépendances, images — lecture seule
│   └── reviewer.md                 <- relit le diff contre les critères de la US — lecture seule
└── skills/
    ├── orchestrer/                 <- LA boucle de l'orchestrateur (session principale)
    ├── pipeline-stage/             <- ajouter une étape au pipeline, avec sa porte de qualité
    └── infra-change/               <- changer l'infra : plan → revue → apply humain
project-docs/
├── PRD.md                          <- exigences produit, utilisateurs, règles et périmètre du MVP
├── ORCHESTRATION.md                <- le schéma, la squad humaine, les rôles, les portes, le contrat
├── PIPELINE.md                     <- le parcours CI/CD, ses portes et les décisions restant à prendre
├── METRICS.md                      <- indicateurs prévus, distinction entre collecte auto et manuelle
├── DEPLOYMENT_ARCHITECTURE.md      <- la cible Compose et les choix opérationnels restant à trancher
├── RAPPORT_TEMPLATE.md             <- gabarit du rapport final (8–12 p. PDF, 9 sections)
└── orchestration-log/              <- le journal des délégations : la preuve que l'orchestration a été VÉCUE
report/
└── evidence/                       <- à créer : captures datées (6 portes rouges, snapshots par jalon, rollback chronométré)
scripts/
└── devops_metrics.py               <- collecte partielle (API GitHub + sondes ponctuelles /health + orchestration-log/)
AGENTS.orchestration.md             <- le bloc à coller dans votre AGENTS.md
```

## Cible de déploiement du projet

Pour le projet Cafétéria Fédérée, le cahier des charges Opérations cible **Docker Compose**, Nginx, PostgreSQL et deux environnements séparés. Les références Ubuntu/SSH qui subsistent dans certains fichiers du kit sont des exemples génériques à adapter, pas des consignes applicables sans décision de l'équipe. La cible retenue doit garder les garanties adaptées : image testée et versionnée, promotion contrôlée, secrets hors dépôt, vérification `/health` et procédure de retour arrière.

## Pourquoi l'orchestrateur est la session principale, et pas un agent de plus

Dans Claude Code, **un sous-agent ne peut pas lancer d'autres sous-agents**. L'orchestrateur doit donc être la conversation principale : c'est elle qui lit l'état du projet, découpe le travail, délègue à `dev`, `pipeline`, `infra`, `secu`, `reviewer`, et recolle les résultats. Le skill `orchestrer` lui donne sa procédure.

Ouvrez d'abord le terminal ou VS Code **dans le dossier du dépôt, celui qui contient `.claude/`**. Depuis le dossier parent, `/orchestrer` et les agents ne sont pas chargés. Prenez une session neuve par story : c'est la première économie de tokens (`ORCHESTRATION.md` §4 ter).

Deux façons de démarrer une session d'orchestration :

```bash
claude                      # puis : /orchestrer US-007
claude "/orchestrer"        # sans argument : il choisit la prochaine US d'après EPIC_EXECUTION.md
```

Avec un autre outil (Codex, Cursor, Copilot…), adaptez les rôles et la boucle aux capacités réelles de délégation et aux permissions de cet outil. Si l'outil ne peut pas lancer des agents indépendants, ces fichiers peuvent guider des revues séquentielles, mais ne créent pas une équipe d'agents ni une séparation de sécurité. Les protections GitHub restent à configurer séparément.

## Ordre de lecture

1. `project-docs/PRD.md` — les besoins et règles produit.
2. `project-docs/ORCHESTRATION.md` — les parcours léger, standard et complet.
3. `project-docs/PIPELINE.md` et `DEPLOYMENT_ARCHITECTURE.md` — cible proposée et décisions à confirmer.
4. `.claude/skills/orchestrer/SKILL.md` — la boucle, étape par étape.

---
created: 2026-12-15
updated: 2026-12-23T21:02:38Z
sources:
  - project-docs/exploration/cahier_des_charges_dev.md
  - project-docs/exploration/cahier_des_charges_operations.md
---

# Pipeline CI/CD — Cafétéria Fédérée

**Référence fonctionnelle et technique :** les deux cahiers des charges listés ci-dessus. Les détails marqués **À décider** ne sont pas établis par ces sources. Le cahier Opérations propose Docker Compose, PostgreSQL 16 et GitHub Actions ; ses exemples sont des points de départ, pas des workflows validés.

## 1. Parcours d'un changement

```text
feature/* ──PR──► develop
                   │ CI : build + tests + pip-audit + gitleaks
                   │ + tests d'intégration PostgreSQL (version à confirmer)
                   ▼
             artefacts/images immuables identifiés par SHA
                   │ déploiement automatique après fusion
                   ▼
             TEST / STAGING ── smoke /health + validation
                                      │ approbation humaine requise
                                      ▼
                           PRODUCTION (même artefact)
```

Le cahier Opérations prévoit le déploiement automatique vers l'environnement de test après fusion sur `develop` et une validation humaine avant la production. La branche de production, les protections GitHub, les approbateurs, le registre et la stratégie de rollback restent **à décider**. Le cahier Développement demande un endpoint `/health` et une image Docker du backend ; l'équipe Ops décrit une pile frontend, backend et PostgreSQL.

## 2. Étapes et portes proposées

| Étape | Déclencheur proposé | Vérification / sortie | Bloque |
|---|---|---|---|
| Build backend et frontend | PR vers `develop` | Images construites sans tag mutable ; identifiant de commit conservé | Étapes suivantes |
| Tests backend (job `backend-tests`) | PR vers `develop` et `main` | `uv run pytest -q` sur PostgreSQL 16 (service de job, image épinglée par digest), Python 3.12 | Fusion |
| Frontend (job `frontend-checks`) | PR vers `develop` et `main` | `npm ci --ignore-scripts`, `npm run build`, `npm run lint`, `npm run lint:arch`, `npm test` (Node 24, lu depuis `frontend/.nvmrc`) | Fusion |
| Dépendances Python (job `pip-audit`) | PR vers `develop` et `main` | `pip-audit` 2.10.1 sur le lockfile exporté ; toute vulnérabilité connue bloque ; exception par `--ignore-vuln <ID>` avec la raison en commentaire ; les dépendances transitives de pip-audit ne sont pas figées (risque faible accepté) | Fusion |
| Dépendances npm (job `npm-audit`) | PR vers `develop` et `main` | `npm audit --audit-level=high` (high et critical bloquent) ; exceptions : retrait par mise à jour de la dépendance ; à défaut, l'avis accepté (identifiant GHSA, raison, date) est noté ici, et modifier la porte (seuil ou commande) passe par un ADR | Fusion |
| Secrets (job `gitleaks`) | PR vers `develop` et `main` | gitleaks 8.30.1 (binaire, SHA-256 vérifié) sur tout l'historique ; exception par `.gitleaks.toml` (règle et raison, jamais le secret) | Fusion |
| Scan d'image | Image construite | Trivy est proposé par le cahier Ops ; seuil bloquant à définir | Publication/déploiement à définir |
| Déploiement TEST | Fusion sur `develop` | Déployer l'image construite, puis vérifier `/health` | Promotion si échec |
| Production | Approbation manuelle après validation | Promouvoir le même artefact, sans rebuild | Aucun déploiement sans approbation |
| Retour arrière | Échec santé ou décision Ops | Revenir à la version précédente ; mécanisme à concevoir | Exploitation |

Les exigences source demandent que les commits déclenchent le build et les tests, et les exemples CI du cahier Ops couvrent tests, pip-audit et Gitleaks. Les noms des jobs obligatoires, les seuils de qualité, le CRAP, les tests d'architecture et les preuves de portes rouges ne sont pas spécifiés dans les cahiers sources : **à décider avec l'équipe et l'enseignant**.

Implémentation : `.github/workflows/ci.yml` (US-016). Permissions `contents: read` ; actions épinglées par SHA de commit ; `persist-credentials: false`. Les cinq jobs sont parallèles et indépendants. Ne jamais lancer `pytest -l` en CI : cette option peut afficher le mot de passe de la base de test (US-013). Ils ne sont des **portes** qu'une fois ajoutés par un humain aux *required status checks* (`develop` et `main`) ; sans cela ce sont des rapports. Gitleaks : binaire figé plutôt que `gitleaks-action`, dont la licence est exigée pour les comptes organisation. Aucun seuil de couverture n'est décidé : aucun n'est appliqué. Preuves de porte rouge/verte (US-016) : liens de runs à ajouter ici après les PR de test.

## 3. Artefacts et promotion

Le cahier Opérations demande des images Docker versionnées par SHA ou version et interdit `latest` en production. Son exemple Compose utilise cependant `${TAG:-latest}` : cette valeur par défaut est en conflit avec cette règle. Pour la configuration effective, rendre `TAG` obligatoire et promouvoir la même image entre TEST et PRODUCTION. L'exemple de déploiement qui reconstruit l'image sur `develop` devra être adapté si l'on veut prouver la promotion du même artefact.

À décider : registre d'images, conservation, méthode d'authentification, signature/empreinte, format des tags et mécanisme de rollback. Aucun secret ne doit être commité ; le cahier Ops prévoit les secrets dans GitHub Actions Secrets et la configuration locale hors Git.

## 4. Branches et environnements

| Branche / événement | Cible proposée | État |
|---|---|---|
| Pull request vers `develop` | CI complète, aucun déploiement | Exemple dans le cahier Ops |
| Fusion sur `develop` | TEST / staging automatique | Exigence du cahier Ops |
| Production | Approbation humaine requise | Exigence du cahier Ops ; branche/tag et approbateurs à préciser |

Les deux environnements doivent avoir des configurations et bases de données séparées ; seule l'entrée HTTPS via Nginx est publique, PostgreSQL n'est pas exposé. Les règles de protection de branches, le nombre de revues et les checks requis sont **à configurer** et ne sont pas prouvés par les seuls cahiers.

## 5. Sécurité, santé et données

- HTTPS via Nginx ; secrets injectés par l'environnement, jamais inscrits dans le code ou les logs.
- Gitleaks, audit des dépendances et scan Trivy selon les exemples du cahier Ops.
- Endpoint `/health` défini côté backend ; son contrat exact (simple disponibilité ou vérification de PostgreSQL également) est à convenir.
- PostgreSQL séparé par environnement. Les sauvegardes et restaurations sont des tâches d'exploitation, pas une porte CI ; leur preuve doit être conservée.
- Les migrations PostgreSQL et leur compatibilité avec le rollback applicatif doivent être définies avant les déploiements réels.

## 6. Éléments à trancher avant d'écrire les workflows définitifs

1. ~~Version de PostgreSQL en CI~~ : décidée, PostgreSQL 16 (`postgres:16-alpine`, digest épinglé dans `ci.yml`) ; le digest est à renouveler lors d'une mise à jour d'image.
2. Registre, runner et approbateurs : à décider. Protection des branches : en place le 2026-12-23 (ruleset GitHub sur `develop` et `main` : PR obligatoire, 0 approbation exigée, 5 contrôles obligatoires, pas de contournement). Tranchés par US-016 : noms des jobs de CI (`backend-tests`, `frontend-checks`, `pip-audit`, `npm-audit`, `gitleaks`) et droits `contents: read`.
3. Seuils de couverture/qualité et modalités de preuve des contrôles : à décider. Tranché par US-016 : politique de vulnérabilités (pip-audit toute vulnérabilité, `npm audit --audit-level=high`, Gitleaks sur tout l'historique).
4. Images finales frontend/backend et promotion immuable entre environnements.
5. Déploiement Compose, rollback réel et stratégie de migration/rétrocompatibilité de la base.

**Preuves attendues :** conserver les liens de runs CI, les résultats de déploiement TEST, l'approbation de production et un exercice de retour arrière. Les six portes rouges du gabarit initial ne sont pas imposées explicitement par les cahiers des charges : leur maintien est à valider pédagogiquement.

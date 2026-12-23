---
created: 2026-09-08T17:38:40Z
updated: 2026-12-23T20:47:11Z
---

# SOLUTION_DESIGN.md — Plateforme de Cafétéria Fédérée

**Répond à :** comment est-ce construit ? En quels Workstreams cela se décompose-t-il ?
**Dépend de :** `PRD.md` + `NFR.md`.

> **Statut : première version, à valider par l'équipe.** Rédigée à partir du cahier Développement (« Dev §x ») et du cahier Opérations (« Ops §x »). Le développement n'a pas commencé : tout ce qui suit décrit la cible.
> **Proposition** = suggestion absente des sources, à confirmer. **À décider** = aucune source ne tranche.

---

## 1. Objet et périmètre

Ce document décide de l'architecture logicielle, du modèle de données, des contrats entre composants et du découpage en Workstreams.

Il ne décide pas :

- du produit et de son périmètre : `PRD.md` ;
- des niveaux de qualité : `NFR.md` ;
- de l'ordre de réalisation : `PLAN.md` ;
- du détail du pipeline et des serveurs : `PIPELINE.md` et `DEPLOYMENT_ARCHITECTURE.md`.

## 2. Workstreams — définition canonique de `WS-NN`

Les termes Workstream, Epic et Milestone sont définis dans `GLOSSARY.md`. WS-01 à WS-05 reprennent les modules du cahier Dev §5.2 ; WS-06 à WS-08 regroupent les responsabilités du cahier Ops §1.1.

| ID | Workstream | Responsabilité | User stories |
|---|---|---|---|
| **WS-01** | Auth & Utilisateurs | Inscription, connexion, rôles, jetons JWT | US-11 |
| **WS-02** | Cafétérias & Entités | Cafétérias, horaires, statut ouvert/fermé, affectation des gérants | US-01, US-07 |
| **WS-03** | Menus & Produits | Produits, catégories, disponibilité | US-02, US-06 |
| **WS-04** | Commandes & Créneaux | Panier, commande, capacité des créneaux, cycle de statut | US-03, US-04, US-05, US-08 |
| **WS-05** | Statistiques | Ventes par cafétéria et vue consolidée | US-09, US-10 |
| **WS-06** | Qualité & Intégration continue | Tests, scans de sécurité, portes de fusion | — |
| **WS-07** | Environnements & Déploiement | Serveurs, conteneurs, Nginx, HTTPS, TEST et PRODUCTION | — |
| **WS-08** | Exploitation | Supervision, alertes, sauvegardes, restauration | — |

**Travail en parallèle :** les modules applicatifs partagent la base et les types du frontend. Figer le schéma et l'API avant de les répartir. WS-06 à WS-08 peuvent être confiés à d'autres personnes que WS-01 à WS-05.

## 3. Vue d'ensemble du système

```text
Navigateur (étudiant, gérant, direction)
        │ HTTPS
        ▼
Nginx ── /        ──► Frontend React (fichiers statiques)
      └─ /api/v1/ ──► Backend FastAPI ──► PostgreSQL
                      api → bll → dal
```

1. Le navigateur charge l'application React.
2. Celle-ci appelle l'API en JSON, avec un jeton JWT pour les actions protégées.
3. Le backend vérifie le rôle et la cafétéria concernée, applique les règles métier, puis lit ou écrit dans PostgreSQL.

**Flux central — passer une commande :** le backend verrouille le créneau, vérifie sa capacité, puis chaque produit. Il copie les prix et enregistre la commande avec ses lignes en une seule transaction. Si le créneau est complet ou un produit indisponible, il répond `409`.

## 4. Carte des composants

| Composant | Possède | Exposition |
|---|---|---|
| **Nginx** | TLS, redirection HTTP vers HTTPS, routage | 80 et 443, seul service public |
| **Frontend** | Interface et panier | Interne, port 80 |
| **Backend** | Règles métier, autorisations, API `/api/v1`, `/health` | Interne, port 8000 |
| **PostgreSQL** | Toutes les données persistantes | Interne, port 5432 |
| **Supervision** | Métriques, logs, alertes | À décider ; ne pas l'exposer sans authentification |

Cette carte existe en deux exemplaires séparés, TEST et PRODUCTION, observés par une supervision commune (Ops §3.1).

**Organisation du backend : les quatre couches du kit** (ADR 8), dans un seul service `backend/`.

| Couche | Rôle |
|---|---|
| `entities/` | Objets du métier, sans framework |
| `dal/` | Seul accès à la base, avec SQLAlchemy |
| `bll/` | Règles métier et autorisations sur les données |
| `api/v1/` | Routes et DTO, sans règle métier |

**Sens des appels** (ADR 13) : `api` → `bll` → `dal`, sans raccourci. Une route n'importe jamais la `dal`. La session de base s'ouvre dans une dépendance FastAPI de la couche `api` (`get_db`, seul import autorisé depuis la `dal`), qui la passe à la `bll`.

Chaque module du cahier Dev §5.2 a ses fichiers dans chaque couche, par exemple `bll/bll_commande.py`. Le cahier demande des modules séparés sans imposer de couches : les deux sont compatibles.

**Organisation du frontend : Feature-Sliced Design**, dans `frontend/`, en commençant avec `app/`, `pages/`, `entities/` et `shared/`.

**Pourquoi suivre le kit :** le projet part de zéro, les skills `scaffold-backend-service` et `scaffold-frontend-app` créent ces structures, et un test vérifie le sens des imports. **Le coût :** plus de fichiers par fonctionnalité et un temps d'apprentissage pour l'équipe. Le raisonnement complet est dans `_ARCHITECTURE_EXPLAINED.md`.

## 5. Pile technique

| Partie | Choix | Source |
|---|---|---|
| Backend | Python 3.12, FastAPI, Pydantic | Dev §5.1, Ops §4.1 |
| Accès aux données | SQLAlchemy 2, Alembic, `psycopg` 3 | Dev §5.1, ADR 12 |
| Dépendances Python | `uv` | ADR 12 |
| Base de données | PostgreSQL 16, y compris en développement et en CI | Dev §5.1, Ops §4.3 |
| Frontend | React, TypeScript, Vite ; Node 24 LTS partout (postes, conteneurs, CI) | Dev §5.1, ADR 14 |
| Style, routage, état | Tailwind CSS, React Router, TanStack Query, Zustand | **Proposition** (kit) |
| Authentification | JWT, argon2 | Dev §7.1 |
| Tests | pytest ; Vitest et Testing Library | **Proposition** pour le frontend (kit) ; Ops §6.2 pour pytest |
| Conteneurs | Docker, Docker Compose | Ops §4 |
| Reverse proxy | Nginx, Let's Encrypt | Ops §5 |
| CI/CD | GitHub Actions, Gitleaks, pip-audit, npm audit, Trivy | Ops §6, §8.2 |
| Supervision | Prometheus, Grafana, Loki, Alertmanager | Ops §7 |
| Registre d'images | `ghcr.io`, lié au dépôt GitHub | **Proposition** |

**Écart avec le kit :** il démarre avec SQLite. Ici, PostgreSQL est utilisé dès le premier jour, car les réservations simultanées ne peuvent pas être testées correctement sur SQLite.

## 6. Couche de données

**PostgreSQL est la seule source de vérité.** Le navigateur ne garde que le panier et les jetons de session.

Le schéma de départ est dans le cahier Dev §4.5. Il ne suffit pas à couvrir toutes les user stories ; les ajouts ci-dessous sont proposés. Une fois créées, les migrations Alembic feront foi.

| Table | Rôle | Origine |
|---|---|---|
| `entite` | Faculté, école ou institut | Dev §4.2 |
| `cafeteria` | Service de restauration d'une entité | Dev §4.2 |
| `horaire_ouverture` | Une plage d'ouverture par jour | Dev §4.2 |
| `categorie_produit`, `produit` | Menu d'une cafétéria | Dev §4.2 |
| `utilisateur` | Compte et rôle | Dev §4.2 |
| `commande`, `ligne_commande` | Commande et produits commandés | Dev §4.2 |
| `creneau_retrait` | Cafétéria, date, heure et capacité | **Proposition** : requis par US-05 |
| `gestionnaire_cafeteria` | Quel gérant administre quelle cafétéria | **Proposition** : requis par PRD §9 |

**Autres changements proposés par rapport au cahier :**

| Changement | Raison |
|---|---|
| Retirer `cafeteria.statut` | Le PRD §5 demande un statut calculé ; une copie stockée deviendrait fausse |
| Relier `commande` à `creneau_retrait` | Permet de compter les places prises |
| Ajouter `produit.actif` | Distingue un produit retiré du menu d'un produit épuisé aujourd'hui |
| `TIMESTAMPTZ` au lieu de `TIMESTAMP` | Évite les décalages horaires |

**Règles à respecter :**

- **Prix :** `prix_unitaire_facture` est copié à la commande et n'est jamais recalculé (Dev §4.4).
- **Statut d'ouverture :** calculé à partir des horaires (PRD §5). Il n'est pas stocké.
- **Capacité :** places restantes = capacité du créneau − commandes non annulées. Le contrôle et l'insertion se font dans la même transaction, avec un verrou sur le créneau (risque R2 de `NFR.md`).
- **Suppression d'un produit :** logique, jamais physique, pour garder l'historique (Dev §5.3).
- **Heures :** **Proposition :** stocker les instants en UTC, et interpréter horaires et créneaux dans le fuseau `America/Port-au-Prince`.

**Cycle d'une commande :**

```text
en_attente ──► confirmee ──► prete ──► recuperee
     │             │
     └──► annulee ◄┘
```

Toute autre transition est refusée avec un `409`. Le cahier Dev parle aussi d'une commande « en cours de préparation » (US-04), absente de sa liste de statuts. **Proposition :** `confirmee` en tient lieu.

**Conventions d'API (Dev §5.3) :** préfixe `/api/v1`, `PATCH` pour les modifications partielles, `401` et `403` pour les accès, `409` pour un conflit métier.

## 7. Flux d'authentification et d'autorisation

**Applicable.**

1. Une personne s'inscrit avec son e-mail et son mot de passe. Son compte est toujours un compte étudiant.
   - Le premier compte direction est créé par une commande du backend, lancée par un administrateur. Aucun mot de passe n'est écrit dans le dépôt.
   - La direction promeut ensuite en gérant un compte déjà inscrit et l'affecte à des cafétérias.
2. À la connexion, le backend compare le mot de passe au hachage argon2.
3. Il émet un jeton d'accès court et un refresh token, qui prouvent l'identité. **Proposition :** 15 minutes et 7 jours.
4. À chaque requête protégée, il relit le compte et son rôle en base.
5. Pour un gérant, il vérifie aussi son affectation dans `gestionnaire_cafeteria`.

| Action | Étudiant | Gérant | Direction |
|---|---|---|---|
| Consulter cafétérias, horaires et menus | Oui | Oui | Oui |
| Voir ses propres commandes | Oui | Oui | Oui |
| Gérer menu, horaires et commandes reçues | Non | Ses cafétérias | Toutes |
| Voir les statistiques d'une cafétéria | Non | Ses cafétérias | Toutes |
| Voir la synthèse et affecter les gérants | Non | Non | Oui |

La consultation des cafétérias, horaires et menus est aussi ouverte **sans connexion** (Q7, tranchée le 2026-12-23). La connexion n'est demandée que pour commander et gérer.

**À décider :** l'endroit où le navigateur garde les jetons. **Proposition :** refresh token dans un cookie `HttpOnly`, inaccessible au JavaScript.

## 8. Architecture temps réel ou interactive

**À sauter pour la V1.** Le PRD §8 exclut les notifications en temps réel ; l'étudiant recharge la page pour voir le statut. Le cahier Dev demandait une notification (US-04, US-08) : voir §15, Q1.

## 9-10. Boucle de mise à jour ou de retour automatisée

**À sauter.** Rien ne se modifie tout seul à partir de l'usage. Le statut ouvert/fermé est calculé, sans apprentissage ni mise à jour automatique.

## 11. Vue d'ensemble du déploiement

**Aujourd'hui :** rien n'est déployé sur un serveur. epic-001 a livré l'environnement local (Docker Compose) et la CI obligatoire sur `develop` et `main` ; epic-002 crée l'environnement TEST. La configuration Compose de développement reste séparée de celle des serveurs.

**Cible :**

```text
feature/* ──PR + CI──► develop ──► TEST (automatique)
                                     │ approbation humaine
                                     ▼
                                PRODUCTION (même image)
```

Le détail est dans `PIPELINE.md` et `DEPLOYMENT_ARCHITECTURE.md`.

**Exemples du cahier Ops à corriger avant de les reprendre :**

| Exemple | Problème | Correction |
|---|---|---|
| Nginx §5.1 : `location /api/` avec `proxy_pass http://backend:8000/;` | Le `/` final retire `/api/` : `/api/v1/…` arrive en `/v1/…`, donc `404` | `proxy_pass http://backend:8000;` |
| Nginx §5.1 : pas de route `/health` | Le contrôle de déploiement §6.3 interroge le frontend, pas l'API | Ajouter `location = /health` vers le backend |
| Frontend §4.2 : Nginx par défaut | Recharger une page interne de l'application renvoie `404` | `try_files $uri /index.html;` |
| Compose §4.3 : `${TAG:-latest}` | Contredit l'interdiction de `latest` (§4) | `${TAG:?TAG requis}` |
| CD §6.3 : `TAG=… docker compose pull && docker compose up -d` | `TAG` ne s'applique qu'à `pull` ; `up` lancerait `latest` | `export TAG=…` avant les deux commandes |
| Backend §4.1 : `HEALTHCHECK` avec `curl` | `curl` est absent de `python:3.12-slim` ; conteneur toujours « unhealthy » | Utiliser Python, ou installer `curl` |
| Compose §4.3 : Nginx et la base sur `backend-net` | Nginx peut joindre PostgreSQL, ce que §4.4 interdit | Réseau dédié au backend et à la base |
| Stack §4.5 : `docker compose down -v` « données conservées » | `-v` supprime le volume, donc les données | `docker compose down` |
| Sauvegarde §9.1 : conteneur `cafeteria-db` | Compose ne donne pas ce nom par défaut | `docker compose exec -T db …` |

## 12. Hypothèses

| Hypothèse | Si elle est fausse |
|---|---|
| Un seul serveur suffit par environnement | Correctif : répartir les services |
| Un seul processus backend tient la charge de midi | Correctif : ajouter des processus |
| Chaque cafétéria a une seule plage d'ouverture par jour, sans passer minuit | Migration de `horaire_ouverture` |
| Toute la direction voit toutes les cafétérias | Refonte des autorisations |
| Une seule monnaie, la gourde (HTG), jamais précisée dans les cahiers | Migration des montants |
| Les comptes sont propres à la plateforme, sans annuaire UEH | **Refonte** de l'authentification |

Aucune de ces hypothèses n'a été vérifiée auprès des cafétérias ou de l'UEH.

## 13. Hors périmètre

- Microservices et Kubernetes : complexité injustifiée à cette échelle (Ops §2.2).
- Haute disponibilité et plusieurs serveurs par environnement.
- Paiement en ligne, notifications en temps réel, application mobile native (PRD §8).
- Historique des modifications de produits et d'horaires.

**À réexaminer :** les notifications (WS-04), si recharger la page gêne réellement les étudiants.

## 14. Registres de décision d'architecture (ADR)

*Les entrées ne sont jamais supprimées, seulement marquées `Dépréciée` avec une date et une raison.*

| # | Décision | Alternative rejetée | Raison | Statut |
|---|---|---|---|---|
| 1 | Monolithe modulaire | Microservices | Un seul artefact à déployer et superviser, équipe réduite | Issue des cahiers |
| 2 | FastAPI, React et PostgreSQL | — | Recommandés par le cahier Dev §5.1 | Issue des cahiers |
| 3 | Docker Compose | Service systemd sur Ubuntu (exemple du kit), Kubernetes | Cible du cahier Ops, adaptée au matériel | Issue des cahiers |
| 4 | Table `creneau_retrait` avec capacité | Heure de retrait libre (cahier Dev §4) | US-05 exige une capacité partagée et limitée | **Proposée** |
| 5 | Table `gestionnaire_cafeteria` (N:N) | Déduire la cafétéria de l'entité du compte ; une colonne `id_cafeteria` dans `utilisateur` | Une entité peut avoir plusieurs cafétérias ; permet plusieurs gérants | Acceptée le 2026-12-23 |
| 6 | Prix copié dans la ligne de commande | Relire le prix du produit | L'historique doit rester exact | Issue des cahiers |
| 7 | Statut ouvert/fermé calculé | Statut stocké (cahier Dev §4.2) | Une seule source de vérité : les horaires | Issue du PRD §5 |
| 8 | Les quatre couches du kit | Deux couches, routes et services | Structure vérifiable par un test et déjà outillée | Acceptée le 2026-12-16 |
| 9 | Adresse d'API relative dans le frontend | Adresse par environnement | Permet la même image sur TEST et en PRODUCTION | Acceptée le 2026-12-23 (en place depuis US-014) |
| 10 | Images identifiées par SHA | Tag `latest` | Savoir ce qui tourne et pouvoir revenir en arrière | Issue des cahiers |
| 11 | PostgreSQL dès le développement | SQLite au départ (kit) | Tester les verrous et les types réels | Acceptée le 2026-12-16 |
| 12 | `uv` et `psycopg` 3 synchrone | `pip` et `requirements.txt` (exemple du cahier Ops) ; pilote asynchrone | Versions verrouillées et Python 3.12 fourni ; code plus simple à écrire et à tester | Acceptée le 2026-12-16 |
| 13 | `api` → `bll` → `dal` sans raccourci ; session ouverte dans une dépendance de `api`. **Seule exception :** `api` importe `app.dal.database.get_db`, rien d'autre de la `dal` | Une route lit la `dal` directement quand il n'y a pas d'autorisation ; `get_db` réexporté par la `bll` | Les autorisations vivent dans la `bll` : un raccourci les contourne sans que personne le voie. Le test d'architecture doit refuser tout autre import `api` → `dal` (Q9, E1-9, E3-1) | Acceptée le 2026-12-23 |
| 14 | Node 24 LTS partout (postes, `Dockerfile.dev`, CI), fixé par `.nvmrc` et `engines` | Garder Node 22 en CI et fixer npm par `packageManager` | Un seul npm, donc un seul format de lockfile ; pas de dépendance à corepack, qui n'est plus livré avec Node à partir de la version 25 (Q10, E1-15) | Acceptée le 2026-12-23 |

## 15. Questions ouvertes

| # | Question | Pourquoi | Avant |
|---|---|---|---|
| Q1 | Suit-on le PRD (ni notifications, ni statistiques par période) ou le cahier Dev (US-04, US-08, US-09) ? | Les deux documents se contredisent | epic-004 |
| Q2 | Qui crée les créneaux, à quel rythme et avec quelle capacité ? | Sans créneau, aucune commande n'est possible ; aucune user story ne le prévoit | epic-004 |
| Q3 | ~~Comment créer les comptes gérant et direction, dont le tout premier ?~~ | **Tranchée le 2026-12-23** : commande backend pour le premier compte direction, puis promotion d'un compte inscrit par la direction (§7, PRD §3) | — |
| Q4 | Production déclenchée par une fusion sur `main` (Ops §2.4) ou par un tag `vX.Y.Z` (`ORCHESTRATION.md`) ? | Deux règles incompatibles dans les documents | epic-007 |
| Q5 | La VM `fds-vm` est retenue (constats : `DEPLOYMENT_ARCHITECTURE.md` §3). L'UEH accepte-t-elle de rediriger deux sous-domaines vers elle ? Porte-t-elle aussi la PRODUCTION ? | Les ports publics 80 et 443 n'arrivent pas sur la VM ; sa mémoire est partagée avec d'autres projets | epic-002 |
| Q6 | Un étudiant peut-il annuler sa commande ? Que devient une commande jamais retirée ? | Aucune source ne le dit ; la place reste occupée | epic-004 |
| Q7 | ~~Les menus sont-ils visibles sans connexion ?~~ | **Tranchée le 2026-12-23** : oui, cafétérias, horaires et menus sont publics (§7, PRD §5 règle 8) | — |
| Q8 | Comment GitHub Actions atteint-il les serveurs : SSH (Ops §6.3) ou un runner installé sur place ? | `fds-vm` a une adresse publique : SSH semble possible, à vérifier depuis GitHub. Un runner sur place est risqué avec un dépôt public | epic-002 |
| Q9 | ~~Une route (`api`) peut-elle appeler la `dal` sans passer par la `bll` ? Si non, où s'ouvre la session de base ?~~ | **Tranchée le 2026-12-23** : non ; session ouverte dans une dépendance de `api` (ADR 13) | — |
| Q10 | ~~Fixer la version de npm (`packageManager`) ou aligner Node entre la CI et les postes ?~~ | **Tranchée le 2026-12-23** : Node 24 LTS partout (ADR 14) | — |

Décideur proposé : toute l'équipe, avec les cafétérias pour Q2 et Q6, et l'enseignant pour Q1.

---

*SOLUTION_DESIGN.md — Plateforme de Cafétéria Fédérée.*

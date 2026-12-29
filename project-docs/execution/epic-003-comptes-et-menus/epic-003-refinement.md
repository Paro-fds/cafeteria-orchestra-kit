---
created: 2026-12-23T21:00:00Z
updated: 2026-12-29T17:14:17Z
---

# Affinage — epic-003-comptes-et-menus

**Objectif :** un étudiant voit où manger, un gérant tient son menu à jour.
**Workstreams :** WS-01 Auth & Utilisateurs, WS-02 Cafétérias & Entités, WS-03 Menus & Produits.
**Terminé quand :** un changement fait par un gérant est visible par un étudiant, et un gérant ne peut pas modifier une autre cafétéria. Les risques R1 et R3 de `NFR.md` ont un test (`PLAN.md`).

> **Statut : ouvert, décisions prises le 2026-12-23 ; lot confirmé, user stories US-017 à US-025 créées.** Tant que l'Epic est ouvert, ses règles vivent ici (`AGENTS.md` §5). Aucune user story n'est créée avant confirmation du lot ci-dessous.

## Décisions déjà prises (2026-12-23)

| Question | Décision | Document |
|---|---|---|
| Q3 — création des comptes | Commande backend pour le premier compte direction ; la direction promeut un compte inscrit en gérant et l'affecte | PRD §3, SOLUTION_DESIGN §7 |
| Q7 — consultation sans connexion | Cafétérias, horaires et menus sont publics | PRD §5 règle 8 |
| Q9 — `api` → `dal` | Interdit ; session ouverte dans une dépendance de `api` | ADR 13 |
| Q10 — Node | Node 24 LTS partout | ADR 14 |

## Constats (lecture du code et des cahiers)

| # | Constat | Conséquence | Statut |
|---|---|---|---|
| E3-1 | `get_db` est dans `app/dal/database.py`. Une route qui veut une session doit donc importer la `dal`, ce que l'ADR 13 interdit. De plus `api` ne peut pas importer `sqlalchemy` (test d'architecture) : une route ne peut pas typer `Session` | L'ADR 13 est inapplicable telle quelle. Voir Q-A | Décidé |
| E3-2 | Sous Windows, Python n'a pas de base de fuseaux IANA : `ZoneInfo("America/Port-au-Prince")` échoue sur les postes sans le paquet PyPI `tzdata`. L'image `python:3.12-slim` n'est pas une garantie non plus | Ajouter `tzdata` aux dépendances du backend (US-021) ; `secu` vérifie l'ajout. Sinon R3 n'est testable qu'en conteneur | À traiter (US-021) |
| E3-3 | Aucune user story ne crée les entités ni les cafétérias. Sans elles, ni US-01, ni l'affectation des gérants, ni les menus ne sont possibles | Voir Q-B | Décidé |
| E3-4 | Le cahier (§4.2) fait de `categorie_produit.libelle` une valeur unique **globale**, sans dire qui crée les catégories | Voir Q-C | Décidé |
| E3-5 | `NFR.md` demande un test « `429` après trop d'essais de connexion ». Nginx n'existe pas encore (epic-002) : la limite doit être dans le backend pour être testée dans cet Epic | Voir Q-E | Décidé |
| E3-6 | Le cahier stocke `cafeteria.statut` ; l'ADR 7 et le PRD §5 le calculent. La migration suit l'ADR 7 : pas de colonne `statut` | Pris en compte (US-021) |
| E3-7 | Le cahier impose `UNIQUE (id_cafeteria, jour_semaine)` : une seule plage par jour, sans coupure à midi ni fermeture après minuit | Voir Q-F | Décidé |
| E3-8 | L'ADR 5 (`gestionnaire_cafeteria`, N:N) est encore **Proposée**, alors qu'US-022 en dépend | Validée (Q-G) | Décidé |
| E3-9 | `utilisateur` exige `nom` et `prenom` ; `id_entite` est nul pour la direction et non précisé pour un étudiant | L'inscription demande nom, prénom, e-mail, mot de passe ; l'entité reste facultative (Q-H) | Décidé |
| E3-10 | Le cahier (§5.3) veut une pagination « systématique » des listes volumineuses. Les listes de cet Epic sont courtes (quelques dizaines de cafétérias, un menu par cafétéria) | Pas de pagination dans cet Epic ; à revoir pour les commandes (epic-004) | Décidé |
| E3-11 | Restes d'epic-001 qui touchent ce code : E1-14 (identifiants français dans `HomePage.tsx`) et E1-16 (tests `/health` sensibles à `localhost`) | E1-14 avec US-021, qui modifie l'accueil ; E1-16 avec US-018 | E1-16 traité (US-018) ; E1-14 à traiter (US-021) |
| E3-12 | `frontend/package.json` accepte déjà Node 22, 24 et 26 ; la CI et `Dockerfile.dev` sont en Node 22 | US-017 resserre `engines` sur Node 24 et ajoute `.nvmrc` (ADR 14) | Traité (US-017, PR #22) |
| E3-13 | Revue d'US-018 : le test d'architecture lit les imports statiques (AST) ; `importlib.import_module` ou `__import__` y échappent, pour toutes les couches. Il manque aussi un cas refusé dédié à `import app.dal` seul, couvert par le même mécanisme | Non bloquant : un contournement volontaire passe, pas un oubli. L'équipe a choisi de le noter comme limite, sans le couvrir : `ws-tech-06` § Tests d'architecture | Décidé |

## Décisions d'affinage (2026-12-23)

Toutes les recommandations ont été retenues. Ces règles vivent ici jusqu'à la clôture, sauf celles qui sont déjà des ADR.

| # | Question | Décision | Où |
|---|---|---|---|
| Q-A | Ouvrir la session dans `api` sans importer la `dal` (E3-1) | `api` importe `app.dal.database.get_db` et rien d'autre de la `dal`. La route ne type pas la session avec SQLAlchemy et la passe à la `bll` | ADR 13 (PR #20) |
| Q-B | Création des entités et des cafétérias (E3-3) | Une commande backend charge `backend/data/cafeterias.json`, fichier versionné. Pas d'écran de gestion dans le MVP | Ici |
| Q-C | Catégories de produit (E3-4) | Liste fixe et commune, créée par la migration. Le gérant choisit sans créer | Ici |
| Q-D | Stockage des jetons | Jeton d'accès en mémoire (15 min). Refresh token (7 jours) dans un cookie `HttpOnly`, `Secure`, `SameSite=Strict`, au chemin `/api/v1/auth` | Ici |
| Q-E | Limite des essais de connexion (E3-5) | Dans le backend, compteur en mémoire sur `/api/v1/auth/login`, par adresse IP et par e-mail, 5 essais par minute, puis `429` | Ici |
| Q-F | Plages d'ouverture (E3-7) | Une seule plage par jour ; la fermeture suit l'ouverture, pas de passage de minuit | Ici |
| Q-G | ADR 5, `gestionnaire_cafeteria` N:N | Acceptée | ADR 5 (PR #20) |
| Q-H | Bibliothèques | PyJWT et argon2-cffi ; `secu` audite l'ajout | Ici |
| E3-9 | Champs d'inscription | Nom, prénom, e-mail, mot de passe ; l'entité est facultative pour un étudiant | Ici |
| E3-10 | Pagination | Aucune dans cet Epic : les listes sont courtes | Ici |

## User stories, dans l'ordre de construction

La numérotation reprend après US-016. Le numéro du cahier (US-01…) est indiqué entre crochets.

| User story | Titre | Résultat vérifiable | Agents | Parcours | Dépend de |
|---|---|---|---|---|---|
| US-017 | Node 24 partout | La CI, `Dockerfile.dev` et `.nvmrc` sont en Node 24 ; le lockfile est accepté partout (ADR 14) | `infra` (Dockerfile), `pipeline` (CI), `dev` (`engines`, `.nvmrc`) | Complet (pipeline) | — |
| US-018 | Couches strictes et session de base | Le test d'architecture refuse `api` → `dal` sauf `get_db` ; tests de `/health` indépendants de `localhost` (E1-16) | `dev` | Standard | — |
| US-019 | Inscription et connexion [US-11] | Un visiteur s'inscrit et devient toujours `etudiant` (test R1) ; connexion, renouvellement, déconnexion ; mot de passe jamais en clair ; `429` après trop d'essais ; pages d'inscription et de connexion | `dev` ; `secu`, `reviewer` | Complet (authentification, schéma, dépendances) | US-018 |
| US-020 | Premier compte direction et contrôle des rôles [US-11] | La commande crée le compte direction sans mot de passe dans le dépôt ; une route réservée renvoie `403` à un autre rôle ; l'interface montre l'espace du rôle | `dev` ; `secu`, `reviewer` | Complet (authentification) | US-019 |
| US-021 | Cafétérias et statut d'ouverture [US-01] | La commande charge entités et cafétérias ; la liste publique montre nom, entité et statut calculé dans le fuseau de Port-au-Prince (test R3) ; page d'accueil | `dev` ; `secu` (`tzdata`), `reviewer` | Complet (schéma, dépendance) | US-018 |
| US-022 | Affectation des gérants | La direction promeut un compte en gérant et l'affecte à des cafétérias ; le gérant ne voit que les siennes | `dev` ; `secu`, `reviewer` | Complet (accès multi-cafétéria) | US-020, US-021 |
| US-023 | Horaires d'une cafétéria [US-07] | Le gérant modifie ses horaires et l'étudiant voit le changement ; une autre cafétéria renvoie `403` | `dev` ; `reviewer` | Complet (accès multi-cafétéria) | US-022 |
| US-024 | Menu public [US-02] | La page d'une cafétéria montre ses produits, leur prix et leur disponibilité, sans connexion | `dev` ; `reviewer` | Complet (schéma) | US-021 |
| US-025 | Gestion des produits [US-06] | Le gérant crée, modifie, rend indisponible et retire un produit (suppression logique) ; l'étudiant voit le changement ; une autre cafétéria renvoie `403` | `dev` ; `secu`, `reviewer` | Complet (accès multi-cafétéria) | US-022, US-024 |

**En parallèle, avec une autre personne et une autre branche :** US-017 avec US-018 ; puis US-021 et US-024 avec US-019 et US-020 (la consultation publique ne dépend pas des comptes). Le parallélisme entre agents suppose les trois conditions d'`ORCHESTRATION.md` §5 bis, et TEST n'existe pas encore : sans TEST, une personne et une story à la fois.

**Couverture du critère de fin :** « visible par un étudiant » → US-023 et US-025 ; « refus pour une autre cafétéria » → US-023 et US-025 ; R1 → US-019 ; R3 → US-021.

**Hors de cet Epic :** commandes, créneaux, statistiques, écran de gestion des entités et cafétérias, mot de passe oublié, Nginx et HTTPS.

## Prérequis humains

- Donner la liste des entités et cafétérias à charger (Q-B) et celle des catégories (Q-C).
- Fusionner la PR #20 (décisions Q3, Q7, Q9, Q10) avant US-018.

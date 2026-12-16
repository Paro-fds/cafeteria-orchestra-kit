---
created: 2026-12-16T15:04:03Z
updated: 2026-12-16T15:04:03Z
---

# CAHIER DES CHARGES
## Équipe Développement — Plateforme de Cafétéria Fédérée
### Université d'État d'Haïti (UEH) — Projet pédagogique DevOps

**Version 1.0**  
**Date :** 12 juillet 2026  
**Équipe Bravetech :** Guerrier Joas · Widmaken Louis · Vaillant Valcin · Paro  

---

## Préambule et portée du document
Ce cahier des charges est destiné à l'équipe Développement du projet « Plateforme de Cafétéria Fédérée », mené dans le cadre du projet pédagogique DevOps de l'UEH. Il couvre exclusivement le périmètre applicatif (analyse du besoin, modèle de données, architecture logicielle, performance et sécurité) et sert de référence pour les phases de conception UML, de développement Frontend/Backend et d'API REST prévues au calendrier du projet.

Conformément à la démarche retenue, ce document ne s'appuie pas sur des entretiens utilisateurs : le problème est déduit directement du contexte institutionnel de l'UEH (multiplicité des entités et de leurs cafétérias) et des objectifs fonctionnels déjà identifiés dans la note de cadrage pédagogique.

---

## 1. Contexte et problématique

### 1.1 Contexte
L'Université d'État d'Haïti (UEH) regroupe plusieurs facultés, écoles et instituts, chacun disposant de son propre service de restauration (cafétéria). Ces cafétérias fonctionnent aujourd'hui de manière cloisonnée : chaque entité gère ses menus, ses horaires et ses commandes indépendamment, sans interconnexion entre elles ni avec une structure centrale de suivi.

Le projet consiste à concevoir une plateforme fédérée qui permet à chaque entité de continuer à gérer sa cafétéria de façon autonome, tout en offrant un portail universitaire unifié, aussi bien pour les étudiants qui consomment que pour l'administration qui pilote l'activité.

### 1.2 Problème côté étudiants
- Aucune visibilité centralisée sur les menus, les prix et la disponibilité réelle des produits dans les différentes cafétérias de l'UEH.
- Obligation de se déplacer physiquement pour connaître les horaires d'ouverture ou vérifier si un plat est encore disponible.
- Files d'attente et perte de temps aux heures d'affluence, faute de pouvoir commander ou réserver à l'avance.
- Absence de solution pour un étudiant souhaitant se restaurer dans la cafétéria d'une autre faculté que la sienne (mobilité inter-facultaire).

### 1.3 Problème côté administration
- Chaque cafétéria gère ses données isolément (souvent de façon manuelle), rendant impossible une vue consolidée au niveau de l'université.
- Absence de statistiques fiables sur les ventes, la fréquentation et les produits populaires, ce qui complique les décisions d'approvisionnement, de tarification et d'allocation de ressources.
- Aucun mécanisme standardisé pour publier ou actualiser menus et horaires, source d'informations obsolètes ou incohérentes pour les étudiants.
- Difficulté, pour la direction de l'UEH, à superviser plusieurs cafétérias appartenant à des entités différentes à partir d'un point d'accès unique.

### 1.4 Enjeu du projet
Construire une plateforme fédérée qui centralise les cafétérias de chaque entité de l'UEH tout en respectant leur autonomie de gestion, et qui offre : un portail unique de consultation et de commande pour les étudiants, ainsi que des outils de gestion et de pilotage statistique pour les administrateurs de cafétéria et la direction de l'université.

---

## 2. Jobs To Be Done (JTBD)
Deux JTBD structurent l'ensemble du besoin fonctionnel : l'un pour les étudiants (consommateurs), l'autre pour l'administration (gestion et pilotage). Toutes les user stories de la section 3 sont rattachées explicitement à l'un de ces deux JTBD.

### 2.1 JTBD n°1 — Étudiant (JTBD-ETU)
> **Quand…** j'ai besoin de me restaurer sur le campus, entre deux cours ou avant un cours,  
> **Je veux…** connaître en temps réel les cafétérias disponibles et leurs menus, et pouvoir commander ou réserver à l'avance,  
> **Afin de…** gagner du temps, éviter les files d'attente et être sûr de trouver ce que je veux manger.

### 2.2 JTBD n°2 — Administration (JTBD-ADM)
> **Quand…** je dois piloter l'activité d'une ou plusieurs cafétérias fédérées de l'UEH,  
> **Je veux…** disposer d'un espace centralisé pour gérer les menus, les horaires et les commandes, et consulter des statistiques de vente en temps réel,  
> **Afin de…** prendre des décisions rapides et éclairées, sans avoir à consolider manuellement des données dispersées entre les entités.

---

## 3. User Stories

### Vue d'ensemble
| ID | JTBD | User Story |
| :---: | :---: | :--- |
| **US-01** | JTBD-ETU | Consulter la liste des cafétérias fédérées et leur statut d'ouverture. |
| **US-02** | JTBD-ETU | Consulter le menu, les prix et la disponibilité des produits d'une cafétéria. |
| **US-03** | JTBD-ETU | Passer une commande à l'avance avec un mode et une heure de retrait. |
| **US-04** | JTBD-ETU | Suivre en temps réel le statut de ma commande. |
| **US-05** | JTBD-ETU | Réserver un créneau de retrait pendant les heures d'affluence. |
| **US-06** | JTBD-ADM | Créer, modifier ou retirer un produit du menu de ma cafétéria. |
| **US-07** | JTBD-ADM | Définir les horaires d'ouverture de ma cafétéria par jour de semaine. |
| **US-08** | JTBD-ADM | Visualiser et faire évoluer le statut des commandes reçues. |
| **US-09** | JTBD-ADM | Consulter des statistiques de vente et de fréquentation de ma cafétéria. |
| **US-10** | JTBD-ADM | Consulter une vue consolidée de toutes les cafétérias fédérées (direction UEH). |
| **US-11** | Transversale | M'authentifier de manière sécurisée avec un rôle associé à mon compte. |

---

### 3.1 Détail des user stories — Volet Étudiant (JTBD-ETU)

#### US-01 — Consulter les cafétérias disponibles
En tant qu'étudiant, je veux voir la liste des cafétérias fédérées et leur statut d'ouverture, afin de choisir où me restaurer sans me déplacer inutilement.
- **Scénario : Affichage des cafétérias ouvertes**
  - **Étant donné que** je suis connecté sur le portail,
  - **Quand** j'accède à la section « Cafétérias »,
  - **Alors** je vois la liste des cafétérias avec leur nom, leur entité de rattachement et leur statut (ouverte/fermée).

#### US-02 — Consulter le menu d'une cafétéria
En tant qu'étudiant, je veux consulter le menu et les prix d'une cafétéria précise, afin de savoir ce qui est disponible avant de m'y rendre.
- **Scénario : Consultation d'un menu**
  - **Étant donné que** je sélectionne une cafétéria dans la liste,
  - **Quand** j'ouvre sa page de menu,
  - **Alors** je vois les produits disponibles avec leur nom, leur prix et leur disponibilité en temps réel.

#### US-03 — Passer une commande à l'avance
En tant qu'étudiant, je veux commander un ou plusieurs produits à l'avance et choisir une heure de retrait, afin d'éviter la file d'attente.
- **Scénario 1 : Commande réussie**
  - **Étant donné que** j'ai ajouté des produits disponibles à mon panier,
  - **Quand** je valide ma commande en choisissant un mode et une heure de retrait,
  - **Alors** ma commande est enregistrée avec le statut « en attente » et un récapitulatif m'est affiché.
- **Scénario 2 : Produit devenu indisponible**
  - **Étant donné qu'**un produit de mon panier devient indisponible avant validation,
  - **Quand** je tente de valider ma commande,
  - **Alors** le système m'avertit et retire automatiquement le produit indisponible de mon panier.

#### US-04 — Suivre le statut de ma commande
En tant qu'étudiant, je veux suivre l'état d'avancement de ma commande, afin de savoir quand aller la chercher.
- **Scénario : Notification de commande prête**
  - **Étant donné que** ma commande est en cours de préparation,
  - **Quand** le personnel de la cafétéria met à jour son statut à « prête »,
  - **Alors** je reçois une notification et le statut est mis à jour sur mon espace.

#### US-05 — Réserver un créneau de retrait
En tant qu'étudiant, je veux réserver un créneau de retrait pendant les heures d'affluence, afin d'être sûr d'être servi à temps.
- **Scénario : Réservation d'un créneau disponible**
  - **Étant donné qu'**un créneau horaire dispose encore de places pour une cafétéria,
  - **Quand** je choisis ce créneau lors de ma commande,
  - **Alors** le nombre de places restantes pour ce créneau diminue et ma réservation est confirmée.

---

### 3.2 Détail des user stories — Volet Administration (JTBD-ADM)

#### US-06 — Gérer les menus et produits
En tant qu'administrateur de cafétéria, je veux créer, modifier ou retirer un produit du menu, afin de tenir l'offre à jour en temps réel.
- **Scénario : Mise à jour de disponibilité**
  - **Étant donné que** je suis connecté en tant qu'administrateur de ma cafétéria,
  - **Quand** je marque un produit comme « indisponible »,
  - **Alors** ce produit n'apparaît plus comme commandable pour les étudiants.

#### US-07 — Gérer les horaires
En tant qu'administrateur de cafétéria, je veux définir les horaires d'ouverture par jour de la semaine, afin que les étudiants voient une information fiable.
- **Scénario : Modification des horaires**
  - **Étant donné que** je modifie l'horaire d'ouverture du lundi,
  - **Quand** j'enregistre la modification,
  - **Alors** le nouvel horaire est immédiatement visible par les étudiants sur le portail.

#### US-08 — Traiter les commandes reçues
En tant qu'administrateur de cafétéria, je veux visualiser et faire évoluer le statut des commandes reçues, afin d'organiser la préparation et le retrait.
- **Scénario : Confirmation d'une commande**
  - **Étant donné qu'**une nouvelle commande arrive avec le statut « en attente »,
  - **Quand** je la confirme,
  - **Alors** son statut passe à « confirmée » et l'étudiant est notifié.

#### US-09 — Consulter les statistiques de vente
En tant qu'administrateur de cafétéria, je veux consulter des statistiques agrégées sur les ventes et la fréquentation, afin de piloter mon activité.
- **Scénario : Tableau de bord des ventes**
  - **Étant donné que** je suis connecté en tant qu'administrateur,
  - **Quand** j'accède au tableau de bord statistiques,
  - **Alors** je vois le chiffre d'affaires, le nombre de commandes et les produits les plus vendus sur une période choisie.

#### US-10 — Vue fédérée multi-cafétérias
En tant que responsable de la direction UEH, je veux consulter une vue consolidée de toutes les cafétérias fédérées, afin de comparer leur activité et prendre des décisions institutionnelles.
- **Scénario : Vue consolidée**
  - **Étant donné que** je me connecte avec le rôle « direction »,
  - **Quand** j'accède au tableau de bord global,
  - **Alors** je vois les statistiques agrégées de toutes les cafétérias, avec un filtre par entité.

---

### 3.3 User story transversale

#### US-11 — Authentification et rôles
En tant qu'utilisateur (étudiant ou administrateur), je veux m'authentifier de manière sécurisée avec un rôle associé, afin d'accéder uniquement aux fonctionnalités qui me concernent.
- **Scénario : Connexion réussie**
  - **Étant donné que** je saisis des identifiants valides,
  - **Quand** je me connecte,
  - **Alors** j'accède à mon espace selon mon rôle (étudiant, administrateur de cafétéria, direction).

---

## 4. Modèle de données

### 4.1 Démarche
Les entités du modèle de données sont dérivées directement des user stories de la section 3 : chaque objet manipulé par une user story (cafétéria, produit, commande, horaire, utilisateur…) devient une entité candidate, et chaque relation exprimée entre deux objets (« un étudiant passe une commande dans une cafétéria », « une cafétéria propose des produits »…) devient une association du modèle.

---

### 4.2 Dictionnaire de données

#### ENTITE — Une faculté, école ou institut de l'UEH
| Attribut | Type | Contrainte / Description |
| :--- | :--- | :--- |
| **id_entite (PK)** | SERIAL | Identifiant unique de l'entité |
| **nom** | VARCHAR(150) | Non nul — ex. « Faculté des Sciences » |
| **type_entite** | VARCHAR(50) | Non nul — faculté / école / institut |
| **description** | TEXT | Optionnel |

#### CAFETERIA — Service de restauration rattaché à une entité
| Attribut | Type | Contrainte / Description |
| :--- | :--- | :--- |
| **id_cafeteria (PK)** | SERIAL | Identifiant unique |
| **id_entite (FK)** | INTEGER | Référence ENTITE — non nul |
| **nom** | VARCHAR(150) | Non nul |
| **localisation** | VARCHAR(255) | Bâtiment / localisation physique |
| **statut** | VARCHAR(20) | « ouverte » / « fermée » — dérivable des horaires, stocké pour la performance |

#### HORAIRE_OUVERTURE — Créneau d'ouverture hebdomadaire d'une cafétéria
| Attribut | Type | Contrainte / Description |
| :--- | :--- | :--- |
| **id_horaire (PK)** | SERIAL | Identifiant unique |
| **id_cafeteria (FK)** | INTEGER | Référence CAFETERIA — non nul |
| **jour_semaine** | SMALLINT | 0 (lundi) à 6 (dimanche) |
| **heure_ouverture** | TIME | Non nul |
| **heure_fermeture** | TIME | Non nul, postérieure à heure_ouverture |

#### CATEGORIE_PRODUIT — Catégorie de menu (entrée, plat, boisson…)
| Attribut | Type | Contrainte / Description |
| :--- | :--- | :--- |
| **id_categorie (PK)** | SERIAL | Identifiant unique |
| **libelle** | VARCHAR(100) | Unique, non nul |

#### PRODUIT — Article proposé au menu d'une cafétéria
| Attribut | Type | Contrainte / Description |
| :--- | :--- | :--- |
| **id_produit (PK)** | SERIAL | Identifiant unique |
| **id_cafeteria (FK)** | INTEGER | Référence CAFETERIA — non nul |
| **id_categorie (FK)** | INTEGER | Référence CATEGORIE_PRODUIT — optionnel |
| **nom** | VARCHAR(150) | Non nul |
| **description** | TEXT | Optionnel |
| **prix_unitaire** | NUMERIC(10,2) | Non nul, ≥ 0 |
| **disponible** | BOOLEAN | Défaut : vrai |

#### UTILISATEUR — Compte étudiant ou administrateur
| Attribut | Type | Contrainte / Description |
| :--- | :--- | :--- |
| **id_utilisateur (PK)** | SERIAL | Identifiant unique |
| **id_entite (FK)** | INTEGER | Référence ENTITE — nul si administrateur direction |
| **nom, prenom** | VARCHAR(100) | Non nuls |
| **email** | VARCHAR(150) | Unique, non nul |
| **mot_de_passe_hash** | VARCHAR(255) | Haché (argon2/bcrypt), jamais en clair |
| **role** | VARCHAR(30) | étudiant / admin_cafeteria / admin_direction |
| **date_creation** | TIMESTAMP | Défaut : date courante |

#### COMMANDE — Commande passée par un étudiant dans une cafétéria
| Attribut | Type | Contrainte / Description |
| :--- | :--- | :--- |
| **id_commande (PK)** | SERIAL | Identifiant unique |
| **id_utilisateur (FK)** | INTEGER | Référence UTILISATEUR — non nul |
| **id_cafeteria (FK)** | INTEGER | Référence CAFETERIA — non nul |
| **date_creation** | TIMESTAMP | Défaut : date courante |
| **heure_retrait_prevue** | TIMESTAMP | Non nul |
| **mode_retrait** | VARCHAR(20) | sur_place / a_emporter |
| **statut** | VARCHAR(20) | en_attente / confirmée / prête / récupérée / annulée |
| **montant_total** | NUMERIC(10,2) | Calculé à partir des lignes de commande |

#### LIGNE_COMMANDE — Association Commande ↔ Produit (table associative)
| Attribut | Type | Contrainte / Description |
| :--- | :--- | :--- |
| **id_commande (PK, FK)** | INTEGER | Référence COMMANDE |
| **id_produit (PK, FK)** | INTEGER | Référence PRODUIT |
| **quantite** | INTEGER | Non nul, > 0 |
| **prix_unitaire_facture** | NUMERIC(10,2) | Copie du prix au moment de la commande (voir §4.4) |

---

### 4.3 Diagramme entité-association

```
+------------------+         1,N       +----------------------+
|      ENTITE      |-------------------|      UTILISATEUR     |
+------------------+                   +----------------------+
| id_entite (PK)   |                   | id_utilisateur (PK)  |
| nom              |                   | id_entite (FK, null) |
| type_entite      |                   | nom, prenom, email   |
| description      |                   | mot_de_passe_hash    |
+------------------+                   | role                 |
         |                             +----------------------+
         | 1,N                                    |
         v                                        | 1,N
+------------------+                              v
|    CAFETERIA     |                   +----------------------+
+------------------+                   |       COMMANDE       |
| id_cafeteria(PK) |-------------------|----------------------|
| id_entite (FK)   | 1,N           1,N | id_commande (PK)     |
| nom, localisation|                   | id_utilisateur (FK)  |
| statut           |                   | id_cafeteria (FK)    |
+------------------+                   | date_creation        |
     |          |                      | heure_retrait_prevue |
     | 1,N      | 1,N                  | mode_retrait, statut |
     v          v                      | montant_total        |
+----------+ +--------------------+    +----------------------+
| HORAIRE  | |      PRODUIT       |               |
+----------+ +--------------------+               | 1,N
| id_hor.. | | id_produit (PK)    |               v
+----------+ | id_cafeteria (FK)  |    +----------------------+
             | id_categorie (FK)  |----|    LIGNE_COMMANDE    |
             | nom, prix, dispon. |1,N +----------------------+
             +--------------------+    | id_commande (PK,FK)  |
                       ^               | id_produit (PK,FK)   |
                       | 0,N           | quantite             |
             +--------------------+    | prix_unitaire_facture|
             | CATEGORIE_PRODUIT  |    +----------------------+
             +--------------------+
             | id_categorie (PK)  |
             | libelle            |
             +--------------------+
```

---

### 4.4 Application des règles de normalisation (1NF / 2NF / 3NF)

#### Première forme normale (1NF)
- Chaque attribut est atomique : aucun champ ne contient de liste ou de valeurs multiples (ex. les horaires ne sont pas stockés comme une chaîne « lundi-vendredi 7h-15h » dans `CAFETERIA`, mais dans une table `HORAIRE_OUVERTURE` avec une ligne par jour).
- Aucun groupe répétitif : une commande à plusieurs produits ne se traduit pas par des colonnes `produit_1`, `produit_2`… dans `COMMANDE`, mais par la table associative `LIGNE_COMMANDE`.

#### Deuxième forme normale (2NF)
- Chaque table possède une clé primaire simple (identifiant auto-incrémenté), à l'exception de `LIGNE_COMMANDE` dont la clé est composite (`id_commande`, `id_produit`).
- Dans `LIGNE_COMMANDE`, les attributs non-clés (`quantite`, `prix_unitaire_facture`) dépendent bien de la totalité de la clé composite et non d'une seule de ses parties : la quantité et le prix facturé n'ont de sens que pour un couple (commande, produit) donné.

#### Troisième forme normale (3NF)
- Aucun attribut non-clé ne dépend d'un autre attribut non-clé (dépendance transitive) : le nom de l'entité n'est pas stocké dans `CAFETERIA` (seule la clé étrangère `id_entite` l'est, le nom est obtenu par jointure) ; de même, le nom de la cafétéria n'est jamais dupliqué dans `PRODUIT` ou `COMMANDE`.
- Cette discipline élimine les anomalies de mise à jour : renommer une entité ou une cafétéria se fait à un seul endroit, sans risque d'incohérence entre plusieurs copies du même nom.

#### Exception assumée : `prix_unitaire_facture`
Le champ `prix_unitaire_facture` de `LIGNE_COMMANDE` duplique en apparence `prix_unitaire` de `PRODUIT`. Il ne s'agit toutefois pas d'une violation de la 3NF : ce n'est pas un attribut descriptif redondant, mais un enregistrement historique (« snapshot ») du prix au moment précis de la commande. Le prix d'un produit pouvant évoluer après coup, il est indispensable de conserver la valeur facturée à l'étudiant pour préserver l'exactitude de l'historique, des statistiques et de la comptabilité — un besoin métier explicite (US-09, US-10), et non une redondance accidentelle.

---

### 4.5 Schéma relationnel PostgreSQL

```sql
CREATE TABLE entite (
  id_entite      SERIAL PRIMARY KEY,
  nom            VARCHAR(150) NOT NULL,
  type_entite    VARCHAR(50)  NOT NULL,  -- faculte, ecole, institut
  description    TEXT
);

CREATE TABLE cafeteria (
  id_cafeteria   SERIAL PRIMARY KEY,
  id_entite      INTEGER NOT NULL REFERENCES entite(id_entite),
  nom            VARCHAR(150) NOT NULL,
  localisation   VARCHAR(255),
  statut         VARCHAR(20) NOT NULL DEFAULT 'fermee'
                 CHECK (statut IN ('ouverte','fermee'))
);

CREATE TABLE horaire_ouverture (
  id_horaire       SERIAL PRIMARY KEY,
  id_cafeteria     INTEGER NOT NULL REFERENCES cafeteria(id_cafeteria) ON DELETE CASCADE,
  jour_semaine     SMALLINT NOT NULL CHECK (jour_semaine BETWEEN 0 AND 6),
  heure_ouverture  TIME NOT NULL,
  heure_fermeture  TIME NOT NULL,
  UNIQUE (id_cafeteria, jour_semaine)
);

CREATE TABLE categorie_produit (
  id_categorie   SERIAL PRIMARY KEY,
  libelle        VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE produit (
  id_produit     SERIAL PRIMARY KEY,
  id_cafeteria   INTEGER NOT NULL REFERENCES cafeteria(id_cafeteria) ON DELETE CASCADE,
  id_categorie   INTEGER REFERENCES categorie_produit(id_categorie),
  nom            VARCHAR(150) NOT NULL,
  description    TEXT,
  prix_unitaire  NUMERIC(10,2) NOT NULL CHECK (prix_unitaire >= 0),
  disponible     BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE utilisateur (
  id_utilisateur     SERIAL PRIMARY KEY,
  id_entite          INTEGER REFERENCES entite(id_entite),
  nom                VARCHAR(100) NOT NULL,
  prenom             VARCHAR(100) NOT NULL,
  email              VARCHAR(150) NOT NULL UNIQUE,
  mot_de_passe_hash  VARCHAR(255) NOT NULL,
  role               VARCHAR(30) NOT NULL 
                     CHECK (role IN ('etudiant','admin_cafeteria','admin_direction')),
  date_creation      TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE commande (
  id_commande            SERIAL PRIMARY KEY,
  id_utilisateur         INTEGER NOT NULL REFERENCES utilisateur(id_utilisateur),
  id_cafeteria           INTEGER NOT NULL REFERENCES cafeteria(id_cafeteria),
  date_creation          TIMESTAMP NOT NULL DEFAULT now(),
  heure_retrait_prevue   TIMESTAMP NOT NULL,
  mode_retrait           VARCHAR(20) NOT NULL 
                         CHECK (mode_retrait IN ('sur_place','a_emporter')),
  statut                 VARCHAR(20) NOT NULL DEFAULT 'en_attente' 
                         CHECK (statut IN ('en_attente','confirmee','prete','recuperee','annulee')),
  montant_total          NUMERIC(10,2) NOT NULL DEFAULT 0
);

CREATE TABLE ligne_commande (
  id_commande            INTEGER NOT NULL REFERENCES commande(id_commande) ON DELETE CASCADE,
  id_produit             INTEGER NOT NULL REFERENCES produit(id_produit),
  quantite               INTEGER NOT NULL CHECK (quantite > 0),
  prix_unitaire_facture  NUMERIC(10,2) NOT NULL,
  PRIMARY KEY (id_commande, id_produit)
);

-- Index de performance
CREATE INDEX idx_produit_cafeteria       ON produit(id_cafeteria);
CREATE INDEX idx_commande_utilisateur    ON commande(id_utilisateur);
CREATE INDEX idx_commande_cafeteria_statut ON commande(id_cafeteria, statut);
CREATE INDEX idx_commande_date           ON commande(date_creation);
```

---

## 5. Architecture logicielle

### 5.1 Style architectural retenu
L'application adopte une **architecture 3-tiers monolithique modulaire**, cohérente avec le périmètre pédagogique du cours DevOps (un seul artefact à conteneuriser et déployer par l'équipe Infrastructure) tout en gardant un code organisé par domaines fonctionnels :
- **Couche présentation :** application front-end (SPA React/Vite), qui consomme exclusivement l'API REST du backend en HTTPS/JSON.
- **Couche application/métier :** backend monolithique, mais découpé en modules internes indépendants (Auth, Cafétérias & Entités, Menus & Produits, Commandes, Statistiques), chacun avec ses propres routes, services et schémas de validation.
- **Couche données :** PostgreSQL, accédé via un ORM (SQLAlchemy) pour bénéficier de requêtes paramétrées et de migrations versionnées.

**Stack technique recommandée :** FastAPI (Python) pour le backend, SQLAlchemy + Alembic pour l'accès aux données et les migrations, React (Vite/TypeScript) pour le frontend. Ce choix facilite la conteneurisation Docker prévue par l'équipe Infrastructure et s'aligne sur les pratiques déjà en place dans les autres projets académiques de l'équipe.

---

### 5.2 Découpage modulaire du backend

| Module | Responsabilités | User stories couvertes |
| :--- | :--- | :---: |
| **Auth & Utilisateurs** | Inscription, connexion, gestion des rôles et des tokens JWT | US-11 |
| **Cafétérias & Entités** | CRUD des entités et cafétérias, gestion des horaires, calcul du statut ouvert/fermé | US-01, US-07 |
| **Menus & Produits** | CRUD des produits et catégories, gestion de la disponibilité | US-02, US-06 |
| **Commandes** | Création de commande, gestion du panier, cycle de statut, créneaux de retrait | US-03, US-04, US-05, US-08 |
| **Statistiques** | Agrégations de ventes par cafétéria et vue consolidée multi-entités | US-09, US-10 |

---

### 5.3 Conventions API REST
- Ressources versionnées sous `/api/v1/…` (ex. `/api/v1/cafeterias`, `/api/v1/produits`, `/api/v1/commandes`).
- Verbes HTTP standards : `GET` (lecture), `POST` (création), `PATCH` (mise à jour partielle), `DELETE` (suppression logique).
- Codes de statut HTTP cohérents : `200/201` en succès, `400` pour requête invalide, `401/403` pour l'authentification/autorisation, `404` pour ressource absente, `409` pour un conflit métier.
- Pagination systématique des listes volumineuses (menus, commandes, statistiques) via des paramètres `limit/offset` ou curseur.
- Documentation générée automatiquement (OpenAPI/Swagger).

---

### 5.4 Interface avec l'équipe Infrastructure
- Le backend est livré sous forme d'image Docker unique, exposant un port HTTP interne.
- Nginx (géré par l'équipe Infrastructure) agit en reverse proxy et termine le TLS/HTTPS.
- La configuration (chaîne de connexion PostgreSQL, clé JWT, origines CORS autorisées) est injectée par variables d'environnement, sans valeur en dur dans le code.
- Un point de terminaison `/health` est exposé pour la supervision et les vérifications de disponibilité (monitoring de l'équipe Ops).

---

## 6. Performance

### 6.1 Optimisations au niveau des données
- Index ciblés sur les colonnes fréquemment filtrées ou jointes : `id_cafeteria` sur `PRODUIT`, `id_utilisateur` et `(id_cafeteria, statut)` sur `COMMANDE`, `date_creation` pour les rapports statistiques.
- Pool de connexions PostgreSQL dimensionné selon la charge attendue, pour éviter la saturation lors des pics.
- Utilisation systématique de jointures / chargement anticipé (*eager loading*) côté ORM pour éviter le problème des requêtes N+1.

### 6.2 Optimisations au niveau applicatif
- Pagination obligatoire sur les listes potentiellement longues (menus, historique de commandes, statistiques détaillées).
- Mise en cache des données peu volatiles (menus, horaires) avec invalidation immédiate dès qu'un administrateur modifie une donnée.
- Traitement asynchrone des notifications pour ne jamais bloquer la réponse HTTP.

### 6.3 Objectifs de performance indicatifs
- Temps de réponse cible **< 300 ms** pour les endpoints de lecture sous charge nominale.
- Temps de réponse cible **< 800 ms** pour la création d'une commande.

---

## 7. Sécurité

### 7.1 Authentification et autorisation
- Authentification par JWT (access token de courte durée + refresh token), transmise uniquement en HTTPS.
- Mots de passe hachés avec un algorithme robuste (`argon2` ou `bcrypt`).
- Autorisation basée sur les rôles (RBAC) : `etudiant`, `admin_cafeteria`, `admin_direction`. Contrôle applicatif de la portée par cafétéria.

### 7.2 Protection des données et des échanges
- Validation stricte de toutes les entrées via des schémas Pydantic.
- Requêtes systématiquement paramétrées via l'ORM pour éliminer tout risque d'injection SQL.
- HTTPS obligatoire de bout en bout et politique CORS restrictive.

### 7.3 Résilience et traçabilité
- Limitation de débit (*rate limiting*) sur les endpoints sensibles.
- Journalisation des actions sensibles sans mots de passe ni tokens.
- Gestion des secrets exclusivement via variables d'environnement.

---

### 7.4 Alignement avec le référentiel OWASP Top 10
| Risque OWASP | Mesure retenue dans ce projet |
| :--- | :--- |
| **Broken Access Control** | RBAC + vérification applicative de la portée par cafétéria |
| **Cryptographic Failures** | Hachage argon2/bcrypt, HTTPS obligatoire, secrets hors du code |
| **Injection** | ORM avec requêtes paramétrées, validation stricte des schémas |
| **Identification & Authentication Failures** | JWT à courte durée de vie, refresh token, rate limiting |
| **Security Logging & Monitoring Failures** | Journalisation des actions sensibles, endpoint `/health` |
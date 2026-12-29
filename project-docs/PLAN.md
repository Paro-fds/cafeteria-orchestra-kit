---
created: 2026-09-08T17:38:40Z
updated: 2026-12-29T17:14:28Z
---

# PLAN.md — Plateforme de Cafétéria Fédérée

**Répond à :** dans quel ordre, regroupé en quels Epics ?
**Dépend de :** `SOLUTION_DESIGN.md` pour les identifiants de Workstream.

> **Statut : proposition à valider par l'équipe.** Le contenu vient des deux cahiers des charges ; le découpage en Epics et leur ordre sont une proposition. Le développement part de zéro : aucune user story n'est commencée.

---

## Vue d'ensemble des Epics

| Epic | Objectif | Workstreams | User stories | Dépend de |
|---|---|---|---|---|
| `epic-001-fondations` ✅ | Une application vide démarre et chaque PR est vérifiée | WS-06, WS-07 | — | — |
| `epic-002-environnement-test` | Chaque fusion sur `develop` arrive seule sur TEST | WS-07 | — | epic-001 |
| `epic-003-comptes-et-menus` | Un étudiant voit où manger, un gérant tient son menu à jour | WS-01, WS-02, WS-03 | US-11, US-01, US-02, US-06, US-07 | epic-001 |
| `epic-004-commandes` | Un étudiant commande pour un créneau, le gérant traite la commande | WS-04 | US-03, US-04, US-05, US-08 | epic-003 |
| `epic-005-statistiques` | Gérants et direction suivent l'activité | WS-05 | US-09, US-10 | epic-004 |
| `epic-006-exploitation` | L'équipe voit les pannes et sait restaurer les données | WS-08 | — | epic-002 |
| `epic-007-production` | La version validée est en ligne, avec un retour arrière prouvé | WS-07, WS-08 | — | epic-005, epic-006 |

**Pourquoi cet ordre :**

- **CI et déploiement d'abord.** Une application presque vide est plus facile à déployer qu'une application complète. Chaque story est ensuite testée et déployée dès sa fusion.
- **Comptes et menus avant les commandes.** Une commande a besoin d'un étudiant, d'un produit et d'une cafétéria.
- **Supervision et sauvegardes avant la production.**

**Différence avec le calendrier Ops §10 :** il place la CI en semaine 10 et le déploiement sur TEST en semaine 11. Ce plan les avance, pour profiter du pipeline pendant tout le développement.

**Rythme :** un Epic à la fois, avec deux exceptions :

- si les serveurs ne sont pas prêts, `epic-003` commence sans attendre `epic-002` ;
- `epic-006` peut avancer en parallèle d'`epic-004` ou d'`epic-005`, par d'autres personnes.

**À décider :** la date de début et celle de la soutenance. Sans elles, aucun Epic n'a d'échéance.

## Orchestration des agents par Epic

Chaque user story passe par `/orchestrer US-NNN`. Les règles, les rôles et le format des briefs sont dans `ORCHESTRATION.md` ; ce tableau dit seulement quels agents prévoir.

| Epic | Agents qui écrivent, dans l'ordre | Vérificateurs | Ce que seul un humain fait |
|---|---|---|---|
| epic-001 | `dev` (structures), `infra` (Compose local), `pipeline` (CI) | `secu`, `reviewer` | Protéger les branches ; rendre la CI obligatoire |
| epic-002 | `infra` (images, Nginx), `pipeline` (déploiement) | `secu` | Préparer le serveur, le domaine et les secrets |
| epic-003 | `dev` | `secu` (authentification), `reviewer` | Répondre à Q3 et Q7 |
| epic-004 | `dev` | `secu` (accès), `reviewer` (concurrence) | Répondre à Q1, Q2 et Q6 |
| epic-005 | `dev` | `secu` (accès), `reviewer` | Vérifier les chiffres affichés |
| epic-006 | `infra`, puis `dev` (route de métriques) | `secu` | Installer sur le serveur ; chronométrer une restauration |
| epic-007 | `pipeline`, `infra` | `secu`, `reviewer` sur l'ensemble | Répondre à Q4 ; approuver la production ; exécuter le retour arrière |

Les questions Q1 à Q8 sont dans `SOLUTION_DESIGN.md` §15.

**Travail en parallèle entre agents :** possible à partir d'epic-003, une fois TEST en place et les trois conditions d'`ORCHESTRATION.md` §5 bis réunies. Jamais pour `infra` ni `pipeline`.

**Preuve :** chaque session en parcours complet laisse une entrée dans `orchestration-log/`, avec le nom de la personne aux commandes. Chaque membre de l'équipe doit avoir dirigé au moins une session.

## Tâches à accomplir — référence

Définies dans le cahier Développement §2, et résumées dans `PRD.md` §2.

| Tâche | User stories | Epics |
|---|---|---|
| **JTBD-ETU** — savoir où manger, commander et éviter l'attente | US-01 à US-05 | epic-003, epic-004 |
| **JTBD-ADM** — gérer et piloter les cafétérias | US-06 à US-10 | epic-003, epic-004, epic-005 |
| Transversale — s'authentifier avec un rôle | US-11 | epic-003 |

## Priorisation MoSCoW

Cette priorisation est une proposition.

| Priorité | Contenu |
|---|---|
| **Must** | US-01 à US-08 et US-11 ; affectation des gérants ; création des créneaux ; tests des règles critiques ; CI ; images versionnées ; TEST et PRODUCTION séparés ; HTTPS ; sauvegarde et restauration testée ; validation humaine avant production |
| **Should** | Statistiques (US-09, US-10) ; supervision et trois alertes minimales ; limitation de débit ; journal des actions sensibles |
| **Could** | Cache des menus ; filtre des statistiques par période ; Blue/Green |
| **Won't (V1)** | Paiement en ligne ; notifications push ou e-mail ; application mobile native ; interface multilingue ; microservices ; Kubernetes ; Terraform complet |

Les statistiques sont en *Should* parce que la plateforme reste utile sans elles. Elles font partie du MVP du PRD : ne les retirer qu'avec l'accord de l'enseignant.

**Deux demandes du cahier Dev sont écartées pour l'instant :** les notifications (US-04, US-08) et les statistiques par période (US-09). Le PRD, plus récent, les exclut. Voir `SOLUTION_DESIGN.md` §15, Q1.

## Détail par Epic

Les user stories détaillées s'écrivent à l'affinage de chaque Epic. Les travaux sans story dans les cahiers (pipeline, serveurs, créneaux…) en reçoivent une, à partir de US-012.

### epic-001-fondations

**Objectif :** toute l'équipe peut lancer le projet, et aucune PR cassée ne passe.

- Structures `backend/` et `frontend/`, créées avec les skills du kit.
- Docker Compose de développement, avec PostgreSQL.
- Connexion à PostgreSQL vérifiée, outil de migration prêt et route `/health`.
- CI sur chaque PR vers `develop` : build, tests, `pip-audit`, `npm audit`, Gitleaks.
- Branches `main` et `develop` protégées.

**Terminé quand :** chaque membre a lancé le projet sur son poste et une PR cassée volontairement est bloquée.

**Statut :** ✅ Terminé — clos le 2026-12-23, voir `project-docs/execution/epic-001-fondations/epic-001-closeout.md`.

### epic-002-environnement-test

**Objectif :** une fusion sur `develop` met à jour le site de test sans intervention.

- VM `fds-vm` : compte réservé au projet, mémoire limitée par conteneur, règles de sécurité du cahier Ops §8.1 vérifiées sans gêner les autres projets.
- Sous-domaines redirigés par l'UEH.
- Images multi-étapes, versionnées par SHA et scannées avec Trivy.
- Nginx avec HTTPS ; PostgreSQL non exposé.
- Déploiement automatique, suivi d'un contrôle de `/health`.

**Terminé quand :** le site de test répond en HTTPS avec la version du dernier commit de `develop`.

### epic-003-comptes-et-menus

**Objectif :** un étudiant sait où manger sans se déplacer.

- Inscription, connexion et rôles (US-11) ; affectation des gérants par la direction.
- Liste des cafétérias et statut d'ouverture (US-01) ; horaires (US-07).
- Menus (US-02) et gestion des produits (US-06).

**Terminé quand :** un changement fait par un gérant est visible par un étudiant, et un gérant ne peut pas modifier une autre cafétéria. Les risques R1 et R3 de `NFR.md` ont un test.

### epic-004-commandes

**Objectif :** un étudiant commande à l'avance et retire son repas à l'heure choisie.

- Gestion des créneaux et de leur capacité.
- Commande (US-03), réservation du créneau (US-05) et suivi (US-04).
- Traitement des commandes par le gérant (US-08).

**Terminé quand :** une commande va de `en_attente` à `recuperee` sur TEST, et un test prouve qu'un créneau ne dépasse jamais sa capacité (R2).

### epic-005-statistiques

**Objectif :** les gérants et la direction décident à partir de chiffres fiables.

- Ventes et produits populaires d'une cafétéria (US-09).
- Vue consolidée, filtrable par entité (US-10).

**Terminé quand :** les totaux correspondent aux commandes d'un jeu de données connu.

### epic-006-exploitation

**Objectif :** l'équipe est alertée d'une panne et sait restaurer les données.

- Prometheus, Grafana, Loki, Alertmanager et les trois alertes minimales (Ops §7).
- Sauvegarde quotidienne, rotation et copie hors du serveur (Ops §9).
- Restauration sur une base vierge, chronométrée et documentée.

**Terminé quand :** une panne provoquée déclenche une alerte et une restauration a réussi.

### epic-007-production

**Objectif :** les utilisateurs accèdent à une version validée, que l'équipe sait annuler.

- Même image que celle validée sur TEST, sans nouveau build.
- Approbation humaine dans GitHub avant la mise en production.
- Exercice de retour à la version précédente, migration de base comprise.
- Tests de disponibilité, documentation finale et démonstration.

**Terminé quand :** la production répond en HTTPS et le retour arrière a été exécuté et chronométré.

## Prochaines étapes immédiates

epic-001 est clos (2026-12-23). Les serveurs ne sont pas prêts : `epic-003` est en cours sans attendre `epic-002` (règle de rythme ci-dessus). Q3, Q7, Q9, Q10 et E1-9 sont tranchées (ADR 13 et 14) ; l'affinage d'`epic-003` est fait.

1. Faire relire et fusionner les PR dans l'ordre de leurs chaînes : #20 puis #22 (US-017), #21 puis #23 (US-018). Passer ensuite US-017 et US-018 à Terminé.
2. Construire la suite d'`epic-003` dans l'ordre de `EPIC_EXECUTION.md` : US-019 → US-020 et, à part, US-021 → US-024.
3. Valider l'ADR 4 (`creneau_retrait`), seule décision encore **Proposée** de `SOLUTION_DESIGN.md` §14, avant `epic-004`.
4. Relancer l'UEH pour les deux sous-domaines (Q5) : `epic-002` en dépend.

Le statut quotidien se suit dans `project-docs/execution/EPIC_EXECUTION.md`, pas ici.

---

*PLAN.md — Plateforme de Cafétéria Fédérée.*

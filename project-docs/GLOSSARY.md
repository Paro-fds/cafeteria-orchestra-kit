---
created: 2026-09-08T17:38:40Z
updated: 2026-12-23T20:50:40Z
---

# GLOSSARY.md — Plateforme de Cafétéria Fédérée

**Répond à :** que veut dire ce terme ? — à consulter dès qu'un mot est ambigu.
**Dépend de :** `PRD.md`, `SOLUTION_DESIGN.md` et `PLAN.md`.

> **Statut : première version, à valider par l'équipe.** Les termes DevOps généraux (CI, image, pipeline…) sont définis dans le cahier Opérations §11 et ne sont pas recopiés ici.

---

## Acteurs et rôles

| Terme | Définition | Identifiant |
|---|---|---|
| **Visiteur** | Personne non connectée. Consulte cafétérias, horaires et menus (PRD §5, règle 8) ; ne commande pas | — |
| **Étudiant** | Consulte les menus, commande et suit ses commandes | `etudiant` |
| **Gérant** | Administre uniquement les cafétérias qui lui sont affectées. Les cahiers disent « administrateur de cafétéria » : c'est la même personne | `admin_cafeteria` |
| **Direction** | Supervise toutes les cafétérias et affecte les gérants | `admin_direction` |
| **Utilisateur** | Toute personne ayant un compte, quel que soit son rôle. Ne pas l'employer pour dire « étudiant » | table `utilisateur` |
| **Équipe Développement / Opérations** | Les deux volets du projet, portés par la même équipe et le même dépôt | — |
| **Agent** | Assistant IA spécialisé (`dev`, `pipeline`, `infra`, `secu`, `reviewer`), jamais une personne de la cafétéria | `.claude/agents/` |
| **Orchestrateur** | Session principale de l'assistant, qui délègue aux agents. Sans rapport avec Kubernetes | skill `orchestrer` |

« Administrateur » seul est ambigu : préciser **gérant** ou **direction**.

---

## Composants du système

| Terme | Définition |
|---|---|
| **Frontend** | Application React exécutée dans le navigateur |
| **Backend** (ou API) | Application FastAPI qui porte les règles métier et les autorisations |
| **Reverse proxy** | Nginx, seul composant exposé à Internet |
| **Supervision** | Prometheus, Grafana, Loki et Alertmanager |
| **TEST** | Environnement mis à jour automatiquement depuis `develop`. « Staging » désigne le même |
| **PRODUCTION** | Environnement des vrais utilisateurs, mis à jour après approbation humaine |

---

## Magasins de données

| Magasin | Contenu | En cas de perte |
|---|---|---|
| **PostgreSQL** (un par environnement) | Comptes, menus, horaires, créneaux, commandes | **Le plus grave** : restaurer la dernière sauvegarde |
| **Sauvegardes** | Copies quotidiennes de PostgreSQL | Plus aucun recours si la base tombe ensuite |
| **Registre d'images** | Versions déployables | Reconstruire depuis Git |
| **Stockage du navigateur** | Jetons de session | Se reconnecter |
| **Prometheus et Loki** | Métriques et logs | Historique perdu, service intact |

---

## Vocabulaire du domaine

| Terme | Définition |
|---|---|
| **Entité** | Faculté, école ou institut de l'UEH. Une entité peut avoir plusieurs cafétérias. À ne pas confondre avec une entité du modèle de données |
| **Cafétéria** | Service de restauration rattaché à une entité |
| **Fédéré** | Chaque cafétéria se gère seule, l'université dispose d'une vue commune |
| **Vue consolidée** | Statistiques de toutes les cafétérias, réservées à la direction |
| **Affectation** | Lien entre un gérant et une cafétéria, décidé par la direction |
| **Portée** | Ensemble des cafétérias sur lesquelles un compte peut agir |
| **Horaire d'ouverture** | Plage d'ouverture d'une cafétéria pour un jour de la semaine |
| **Statut d'une cafétéria** | `ouverte` ou `fermee`, calculé à partir des horaires |
| **Créneau** (de retrait) | Date et heure de retrait, avec une capacité limitée. Différent de l'horaire d'ouverture, même si le cahier Dev emploie « créneau » pour les deux |
| **Capacité** | Nombre maximal de commandes par créneau, et non de plats |
| **Réservation** | Place prise dans un créneau par une commande. Il n'existe pas de réservation sans commande |
| **Retrait** | Remise de la commande, `sur_place` ou `a_emporter` |
| **Disponible** | Produit que l'on peut commander maintenant. Ce n'est pas une quantité en stock |
| **Prix facturé** | Prix copié au moment de la commande, qui ne change plus |
| **Commande annulée** | Libère sa place dans le créneau et ne compte pas dans les ventes |

**Statuts d'une commande :** `en_attente` (reçue) → `confirmee` (acceptée, en préparation) → `prete` (à retirer) → `recuperee` (remise). `annulee` est possible avant `prete`.

**Promotion :** mise en production de l'image déjà validée sur TEST, sans la reconstruire.

---

## Workstream, Epic et Milestone

- **Workstream** = *quel domaine fonctionnel*. Ne se termine jamais. Peut être revisité par un Epic ultérieur. Identifiant : `WS-NN` (deux chiffres).
- **Epic** = *quand, et quelle quantité à la fois*. Étape de construction séquentielle et bornée dans le temps. Identifiant : `epic-NNN-name` (dossier à trois chiffres).
- **Milestone** = *ce qui est livré*. La représentation GitHub d'un Epic — et non un quatrième concept distinct.

Les Workstreams de ce projet (WS-01 à WS-08) sont définis dans `SOLUTION_DESIGN.md` §2, et les Epics dans `PLAN.md`.

**User story :** besoin utilisateur vérifiable. US-01 à US-11 des cahiers et du PRD deviennent US-001 à US-011 dans les fichiers de suivi ; les nouvelles commencent à US-012.

---

## Documents du projet

- Sources du projet : `PRD.md` §11.
- Rôle et moment de mise à jour de chaque document : `PROJECT_WORKFLOW.md`.

---

*GLOSSARY.md — Plateforme de Cafétéria Fédérée.*

---
created: 2026-09-08T17:38:40Z
updated: 2026-12-29T17:14:17Z
---

# EPIC_EXECUTION.md — Plateforme de Cafétéria Fédérée

**Répond à :** quel est le statut de chaque user story, à l'instant ?
**Dépend de :** `PLAN.md` pour les noms des Epics.

> **Statut : suivi dérivé, non rédigé par réflexion.** Ce fichier se remplit de lui-même à mesure que les Epics de `PLAN.md` sont travaillés et que les user stories se closent — il n'y a rien à rédiger à l'avance ici.
>
> **Contrôle à exécuter, et non contenu à imaginer :**
> 1. Ce tableau est-il encore vrai à l'instant, ou le statut d'une user story a-t-il changé sans que ce fichier soit mis à jour ?
> 2. Chaque Epic de `PLAN.md` a-t-il une section correspondante ici, dans le même ordre ?

---

## epic-001-fondations

**Workstreams :** WS-06 Qualité & Intégration continue, WS-07 Environnements & Déploiement
**Statut :** ✅ Terminé — clos le 2026-12-23, voir [epic-001-closeout.md](epic-001-fondations/epic-001-closeout.md). Affinage (historique) : [epic-001-refinement.md](epic-001-fondations/epic-001-refinement.md)

Périmètre consolidé dans [ws-func-06](../functional-specs/ws-func-06-qualite-integration-continue.md) / [ws-tech-06](../technical-specs/ws-tech-06-qualite-integration-continue.md) et [ws-func-07](../functional-specs/ws-func-07-environnements-deploiement.md) / [ws-tech-07](../technical-specs/ws-tech-07-environnements-deploiement.md).

| User story | Titre | Statut | Spec |
|---|---|---|---|
| US-012 | Base PostgreSQL locale | ✅ Terminé | [US-012.md](epic-001-fondations/US-012.md) |
| US-013 | Structure du backend | ✅ Terminé | [US-013.md](epic-001-fondations/US-013.md) |
| US-014 | Structure du frontend | ✅ Terminé | [US-014.md](epic-001-fondations/US-014.md) |
| US-015 | Lancer toute l'application | ✅ Terminé | [US-015.md](epic-001-fondations/US-015.md) |
| US-016 | Intégration continue | ✅ Terminé | [US-016.md](epic-001-fondations/US-016.md) |

---

## epic-003-comptes-et-menus

**Workstreams :** WS-01 Auth & Utilisateurs, WS-02 Cafétérias & Entités, WS-03 Menus & Produits
**Statut :** 🟡 En cours — affinage fait, user stories créées. Affinage : [epic-003-refinement.md](epic-003-comptes-et-menus/epic-003-refinement.md)

Commencé sans attendre epic-002, car les serveurs ne sont pas prêts (`PLAN.md`, Rythme). **Ordre de construction :** US-017 et US-018 d'abord ; puis US-019 → US-020 et, à part, US-021 → US-024 ; ensuite US-022 → US-023 et US-025. Dépendances détaillées dans le fichier d'affinage.

| User story | Titre | Statut | Spec |
|---|---|---|---|
| US-017 | Node 24 partout | 🟡 En cours — PR #22 | [US-017.md](epic-003-comptes-et-menus/US-017.md) |
| US-018 | Couches strictes et session de base | 🟡 En cours — PR #23 | [US-018.md](epic-003-comptes-et-menus/US-018.md) |
| US-019 | Inscription et connexion | 🔲 À faire | [US-019.md](epic-003-comptes-et-menus/US-019.md) |
| US-020 | Premier compte direction et contrôle des rôles | 🔲 À faire | [US-020.md](epic-003-comptes-et-menus/US-020.md) |
| US-021 | Cafétérias et statut d'ouverture | 🔲 À faire | [US-021.md](epic-003-comptes-et-menus/US-021.md) |
| US-022 | Affectation des gérants | 🔲 À faire | [US-022.md](epic-003-comptes-et-menus/US-022.md) |
| US-023 | Horaires d'une cafétéria | 🔲 À faire | [US-023.md](epic-003-comptes-et-menus/US-023.md) |
| US-024 | Menu public | 🔲 À faire | [US-024.md](epic-003-comptes-et-menus/US-024.md) |
| US-025 | Gestion des produits | 🔲 À faire | [US-025.md](epic-003-comptes-et-menus/US-025.md) |

---

*EPIC_EXECUTION.md — Plateforme de Cafétéria Fédérée.*

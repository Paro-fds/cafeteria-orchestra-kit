---
created: 2026-09-08T17:38:40Z
updated: 2026-12-16T14:23:49Z
---

# PLAN.md — [Nom du projet]

**Répond à :** dans quel ordre, regroupé en quels Epics ?
**Dépend de :** `SOLUTION_DESIGN.md` pour les identifiants de Workstream.

> **Statut : structure de départ.** Toutes les sections sont génériques (motifs de séquencement et de priorisation, aucun contenu propre au produit à ce stade).

> **Rappel de vocabulaire (générique — voir aussi `GLOSSARY.md` § Workstream, Epic et Milestone) :**
> - **Epic** = *quand, et quelle quantité à la fois*. Étape de construction séquentielle et bornée dans le temps, regroupant un ou plusieurs Workstreams (définis dans `SOLUTION_DESIGN.md`). Identifiant `epic-NNN-name` (dossier à trois chiffres).
> - **User story** = l'unité concrète de travail à l'intérieur d'un Epic. Identifiant `US-NNN`, séquentiel sur tout le projet, jamais remis à zéro par Epic.
> - **Milestone** = ce qui est livré — la représentation GitHub d'un Epic, dès lors qu'un outil de suivi est utilisé.

---

## Vue d'ensemble des Epics

> 1. Dans quel ordre les domaines fonctionnels seront-ils réellement travaillés, et pourquoi cet ordre ?
> 2. Un Epic est-il bloqué par l'achèvement d'un autre ?
> 3. Deux Epics pourraient-ils véritablement avancer en parallèle, ou le séquentiel est-il réellement nécessaire ici — et pourquoi ?

*(À écrire — énoncez explicitement si ce projet travaille les Epics de façon séquentielle, un à la fois, ou autorise le travail en parallèle)*

## Tâches à accomplir — référence

*Renvoi vers `PRD.md` § Tâches à accomplir, et non une seconde copie.*

> 1. Chaque tâche à accomplir correspond-elle à exactement un Epic, ou l'une d'elles s'étend-elle sur plusieurs ?

## Priorisation MoSCoW

> 1. Pour chaque tâche à accomplir, qu'est-ce qui est vraiment *Must-have* (indispensable), par opposition à *Should* (souhaitable), *Could* (possible) ou *Won't* (exclu) pour la V1 ?
> 2. Quel est le coût de s'être trompé sur quelque chose marqué indispensable et qui se révèle inutile ?
> 3. Y a-t-il quelque chose marqué exclu dont on risque quand même de vous parler — et qui vaut d'être énoncé explicitement plutôt qu'abandonné en silence ?

*(À écrire)*

## Détail par Epic

*Une section par Epic, une fois les Epics ci-dessus identifiés.*

> **Questions à se poser, pour chaque Epic :**
> 1. Que livre cet Epic que le précédent ne livrait pas ?
> 2. Quel ou quels Workstreams touche-t-il principalement ?
> 3. Quel est l'objectif en une phrase qu'une partie prenante pourrait répéter correctement ?

*(À écrire)*

## Prochaines étapes immédiates

> 1. Quelle est la toute prochaine action concrète — et non une reformulation de la feuille de route entière ?
> 2. Cette section risque-t-elle de devenir vite obsolète — le statut au quotidien devrait-il plutôt vivre dans un suivi dédié (`project-docs/execution/EPIC_EXECUTION.md`) ?

*(À écrire)*

---

*PLAN.md — [Nom du projet] — structure de départ issue de `project-init-kit-fr/`.*

---
created: 2026-09-08T17:38:40Z
updated: 2026-12-16T15:04:03Z
---

# PROJECT_WORKFLOW.md — Plateforme de Cafétéria Fédérée

**Répond à :** comment le travail circule-t-il réellement, et quel document dois-je toucher et quand ?
**Dépend de :** tout ce qui précède — c'est le tissu conjonctif.

> **Statut : première version, à valider par l'équipe.** **Proposition** = suggestion absente des cahiers des charges, à confirmer.

---

## Quel document mettre à jour, et quand

*Générique — réutilisez ce tableau tel quel, en n'ajustant les noms de documents que s'ils changent.*

| Document | Granularité | Mis à jour quand |
|---|---|---|
| `project-docs/execution/EPIC_EXECUTION.md` | Par user story | En continu — chaque fois que le statut d'une user story change |
| `project-docs/functional-specs/`, `project-docs/technical-specs/` | Par Workstream | De façon incrémentale, à mesure qu'une user story est livrée |
| `project-docs/reviews/` | **Par constat** | **À l'instant où une croyance se révèle fausse** — et non à la fin du travail. Voir le README de ce dossier ; c'est la ligne la plus souvent ignorée, et la seule dont le coût augmente avec l'attente |
| `project-docs/PLAN.md` | Par Epic | Seulement quand un Epic entier commence ou s'achève |
| `project-docs/PRD.md` | Par décision | Seulement quand une véritable décision de produit ou de périmètre change |
| `project-docs/SOLUTION_DESIGN.md` (§ ADR) | Par décision d'architecture | Quand un véritable choix d'architecture est fait ou change |
| `project-docs/NFR.md` | Par exigence | Quand une exigence de qualité, un risque ou une dépendance apparaît ou change |
| `project-docs/GLOSSARY.md` | Par terme | Avant qu'un terme nouveau ou ambigu ne soit employé ailleurs |
| `project-docs/learnings/` | Par pratique réutilisable | Quand une revue se révèle vraie au-delà de cette base de code. Écrit après coup, délibérément — contrairement à une revue |
| `project-docs/PROJECT_WORKFLOW.md` | Par convention | Quand une convention de processus change |
| `CLAUDE.md` / `AGENTS.md` | Faits critiques pour une session | Quand change un fait que chaque session doit connaître |
| `project-docs/execution/epic-NNN-*/epic-NNN-refinement.md` | Par Epic | Écrit à l'affinage, avant qu'aucune user story n'existe, mis à jour tant que l'Epic est ouvert. **Le seul endroit où une règle en cours de travail peut vivre** — vidé dans les documents ci-dessus à la clôture de l'Epic |
| `project-docs/PIPELINE.md` | Par porte ou étape | Quand une étape, un seuil ou une règle de promotion change |
| `project-docs/DEPLOYMENT_ARCHITECTURE.md` | Par choix d'infrastructure | Quand un serveur, un réseau, un domaine ou une procédure change |
| `project-docs/METRICS.md` | Par mesure | Quand un indicateur est mesuré ou qu'une cible est décidée |
| `project-docs/orchestration-log/` | Par session d'orchestration | À la fin d'une session en parcours complet |
| `project-docs/exploration/` | Jamais mis à jour | Écrit une fois, gardé tel qu'il est arrivé, jamais rangé et jamais cité comme une décision |

> **Questions à se poser :**
> 1. Pour chaque document, quel événement du monde réel devrait déclencher sa mise à jour ?
> 2. Un document est-il mis à jour selon un calendrier au lieu de l'être quand le fait qu'il porte change réellement — signe qu'il n'est peut-être pas le bon propriétaire de ce fait ?
> 3. Quelle ligne, ici, ne s'est jamais déclenchée une seule fois ? Un `reviews/` intact après du travail réel ne veut pas dire que rien n'a été appris ; cela veut dire que les constats sont partis dans une conversation qui n'existe plus.
> 4. Prenez la dernière règle que vous avez appliquée. Quelle ligne ci-dessus en est propriétaire, et y est-elle réellement écrite — ou n'existe-t-elle que dans une revue, un message de commit, ou la tête d'un agent ? Une règle que l'équipe ne peut pas consulter est une règle qu'un seul d'entre vous suit.

---

## Suivi du travail (outil de suivi)

Le cahier Opérations demande un seul dépôt et un seul backlog pour les deux équipes, sans nommer d'outil.

**Proposition :** suivre le travail dans des fichiers, et se servir de GitHub pour les PR, les revues et le pipeline.

- Le statut de chaque user story est dans `project-docs/execution/EPIC_EXECUTION.md`.
- Chaque user story a son fichier, sous `project-docs/execution/`.
- Pas d'issues, de Milestones ni de tableau GitHub Projects : un seul endroit à tenir à jour.

Si l'équipe confirme, supprimer l'option GitHub de `CLAUDE.md`. Sinon, y garder l'option GitHub et configurer les skills `epic` et `user-story`.

**États :**

| État | Signification | Qui fait avancer |
|---|---|---|
| 🔲 À faire | Écrite, pas commencée | L'équipe choisit la prochaine story |
| 🟡 En cours | Une personne y travaille sur sa branche | La personne responsable |
| ✅ Terminé | Fusionnée et définition du « terminé » respectée | La personne qui a relu et fusionné |

Une story en revue ou bloquée reste « En cours », avec la raison ou le lien de la PR à côté.

**Parcours d'un changement :**

1. Créer `feature/US-NNN-<slug>` depuis `develop`.
2. Développer avec les tests, puis ouvrir une PR vers `develop`.
3. Attendre une CI verte et l'approbation d'une autre personne de l'équipe.
4. Fusionner : le déploiement sur TEST est automatique (à partir d'epic-002).
5. Passer en production après une approbation humaine (epic-007).

---

## Format de user story

Voir `project-docs/templates/user-story.md` — copie du même format, ne le dupliquez pas ici.

---

## Définition du « terminé » (au niveau du projet)

**Proposition :** une user story est terminée quand :

- [ ] ses critères d'acceptation sont vérifiés, avec une preuve (test, capture ou commande et sa sortie) ;
- [ ] ses règles métier ont des tests automatisés, y compris les refus d'accès ;
- [ ] la CI est verte, sans porte désactivée ;
- [ ] une autre personne a relu et approuvé la PR ;
- [ ] aucun secret n'est présent dans le code ou les logs ;
- [ ] toute migration a été appliquée sur PostgreSQL et son effet sur un retour arrière est noté ;
- [ ] les documents concernés et `EPIC_EXECUTION.md` sont à jour ;
- [ ] elle fonctionne sur TEST (à partir d'epic-002).

---

## Référence de vocabulaire

Chaque terme employé dans les spécifications, dans ce document et dans les conversations doit se résoudre dans `GLOSSARY.md`.

> **Question :** chaque terme employé dans les spécifications est-il traçable jusqu'à une entrée du glossaire ?

---

## Étapes d'amorçage

**Par chaque personne, une fois par clone :**

```bash
git config core.hooksPath .githooks
```

Une commande, une fois par clone. Elle active `.githooks/pre-commit`, qui estampille `updated:` en UTC sur chaque fichier markdown indexé. Sautez-la et les dates cessent de bouger en silence, ce qui est pire que de ne pas en avoir — une date présente et fausse se lit comme vraie.

**Par l'équipe, une seule fois :**

1. Créer la branche `develop` depuis `main`.
2. Protéger `main` et `develop` : PR obligatoire, une approbation, pas de force push.
3. Inviter tous les membres de l'équipe.
4. Répartir les quatre casquettes de `ORCHESTRATION.md` §2 bis.
5. Confirmer l'outil de suivi et ajuster `CLAUDE.md`.
6. Ajouter la CI aux contrôles obligatoires, une fois le premier workflow en place.

---

*PROJECT_WORKFLOW.md — Plateforme de Cafétéria Fédérée.*

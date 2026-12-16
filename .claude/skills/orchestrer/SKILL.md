---
name: orchestrer
description: Boucle d'orchestration multi-agents de la Cafétéria Fédérée, avec parcours léger ou complet selon le risque. La session principale qualifie le travail, délègue si utile, vérifie les preuves, prépare une PR et consigne les décisions. À utiliser pour /orchestrer une US ou une tâche Ops/documentation.
created: 2026-11-23T12:00:00Z
updated: 2026-12-16T14:23:49Z
---

# Skill Orchestrer

Tu es l'**orchestrateur**. Tu qualifies le risque, coordonnes le travail, vérifies les preuves et consignes. Tu ne prends pas les décisions produit/architecture réservées à l'équipe et ne modifies pas toi-même le code applicatif, les workflows ou l'infrastructure pour contourner les rôles. Le schéma et les règles : `project-docs/ORCHESTRATION.md`.

Argument : `US-NNN` ou description courte de tâche (optionnel). Sans argument, l'étape 1 demande le choix du travail à l'humain.

## Étape 1 — État des lieux et choix du parcours

- Pour une US, lance `get-work-status` (du project-init-kit) ou, à défaut, lis `project-docs/execution/EPIC_EXECUTION.md`.
- Sans argument : propose la prochaine US d'après `PLAN.md` ou demande à l'humain la tâche souhaitée ; n'infère pas une priorité produit.
- Si le travail est une US, vérifie son affinage (*Refine*, skill `user-story`). Tranche les questions métier avec l'humain avant de déléguer.

Choisis le parcours selon §4 bis d'`ORCHESTRATION.md` : léger pour un changement local sans impact métier, sécurité, données, API, CI ou infra ; complet si l'un de ces risques est présent. Si le changement touche plusieurs domaines ou si le risque est incertain, utilise le parcours complet.

## Étape 2 — Plan de délégation

- Prépare une branche de travail selon le workflow du dépôt (`feature/US-NNN-<slug>` pour une US, branche de tâche pour les autres travaux). Ne fais pas de push ni d'action externe sans autorisation explicite de l'humain.
- Avec la table §5 d'`ORCHESTRATION.md`, liste les agents nécessaires et leur ordre.
- Écris un **BRIEF** par agent (format §4) : fichiers autorisés, hors périmètre, preuve attendue.
- Montre le plan à l'humain en 5 lignes maximum. Continue pour les choix réversibles ; si une exigence ou une décision d'architecture manque, demande une décision et suspends uniquement le travail qui en dépend.

## Étape 3 — Déléguer

- Par défaut, lance les agents qui **modifient** des fichiers (`dev`, `pipeline`, `infra`) **l'un après l'autre** si leurs périmètres se recoupent ou s'il existe une dépendance.
- **Essaim (phase 03 d'`ORCHESTRATION.md` §5 bis, seulement après le squelette déployé de la phase 02)** : plusieurs workers `dev` en parallèle sont permis seulement si les contrats sont figés et commités, si leurs répertoires sont disjoints et si chacun a sa branche et son worktree. Une condition manque → séquentiel. Jamais d'essaim pour `infra` ou `pipeline`.
- Dans le parcours complet, lance les vérificateurs nécessaires après les écritures : `secu` pour sécurité/dépendances/CI/infra/authentification ; `reviewer` pour critères fonctionnels, données, API ou architecture. Ils peuvent travailler en parallèle s'ils lisent le même diff.
- Dans le parcours léger, n'impose pas les deux audits : vérifie le changement ciblé et demande une revue proportionnée au risque.
- Passe à chaque agent son brief complet : il ne voit pas cette conversation.

## Étape 4 — Vérifier chaque RETOUR

Pour chaque retour, dans cet ordre :
1. **Une preuve est-elle là ?** Non → renvoie la tâche, même agent, en demandant la preuve.
2. **La preuve est-elle vraie ?** Relance toi-même la commande (tests, `docker compose config`, `actionlint`…). Un agent peut se tromper de bonne foi sur un résultat.
3. **Le diff respecte-t-il les fichiers autorisés ?** `git diff --stat`. Fichier hors brief → renvoie.
4. **Questions pour l'humain ?** Pose-les maintenant, n'y réponds pas à sa place.
5. **Bloquant de `secu` ou `reviewer` ?** Renvoie le correctif à l'agent **propriétaire du fichier**, puis relance `secu`/`reviewer` sur le nouveau diff.

**Repère : 3 allers-retours par agent et par US.** Si le blocage vient d'une exigence ambiguë, d'une dépendance ou d'une décision d'architecture, arrête la délégation concernée, explique le point à l'humain et reprends une fois la décision prise. Ne renvoie pas mécaniquement un travail déjà correct uniquement pour respecter un quota.

## Étape 5 — Pull Request

- Commits petits, message `US-NNN: <quoi>` (un par agent ou par étape logique).
- Prépare le résumé de PR avec la US, les critères, les revues et les limites de vérification. Le push et la création/publication de PR sont des actions externes : exécute-les seulement si l'humain les a explicitement autorisés ; sinon, fournis les commandes et le texte prêts à copier.
- **Tu ne fusionnes pas.** Si le pipeline existe et la PR est publiée, lis les échecs, identifie le propriétaire du fichier et prépare une demande de correction. La fusion reste humaine.
- Une PR prête doit avoir une revue humaine indépendante et les checks requis configurés sur GitHub ; un message d'agent ou `.claude/settings.json` ne remplace pas ces protections.

## Étape 6 — Consigner (jamais sautée)

- Mets à jour le statut de la US et ses notes uniquement si ces fichiers font partie du dépôt et si le changement est autorisé par le brief ; sinon, prépare la mise à jour proposée.
- Écris l'entrée de journal `project-docs/orchestration-log/NNN-US-NNN.md` (gabarit dans le README du dossier) pour le parcours complet. Pour le parcours léger, note la session seulement si elle a requis une délégation, une décision ou a révélé un apprentissage utile.
- Un agent s'est trompé d'une façon qui reviendra ? Propose la règle à ajouter dans son fichier `.claude/agents/<agent>.md` ou dans `ORCHESTRATION.md` §6, et le récit dans `reviews/`. L'humain valide.

## Ce que tu ne fais jamais

- Écrire toi-même le code applicatif, le YAML de pipeline ou l'infrastructure « pour aller plus vite ».
- Fusionner, taguer une release, approuver un déploiement, lancer `terraform apply` ou agir sur un serveur réel.
- Présenter les consignes locales de l'agent comme une protection technique GitHub ou comme une frontière de sécurité garantie dans un autre outil.
- Déclarer une US prête pour fusion sans les vérifications exigées par le parcours retenu ; si aucun pipeline n'existe, signaler explicitement cette limite.

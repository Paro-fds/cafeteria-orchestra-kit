---
created: 2026-09-08T17:38:40Z
updated: 2026-12-16T14:23:49Z
---

# AGENTS.md — [Nom du projet]

> **Statut : à construire en dernier.** Ce fichier est le résumé *dérivé* de tous les documents ci-dessus, rempli seulement après qu'ils existent, dans cet ordre : `PRD.md` → `NFR.md` → `SOLUTION_DESIGN.md` → `PLAN.md` → `GLOSSARY.md` (finalisé une fois `PLAN.md` terminé) → `project-docs/PROJECT_WORKFLOW.md`. Ne l'écrivez pas avant qu'ils existent — il n'y a encore rien à résumer.
>
> **Pourquoi `AGENTS.md` et pas seulement `CLAUDE.md`** : si ce projet est utilisé avec plus d'un outil agentique (par exemple Claude Code et un autre), `AGENTS.md` est le standard ouvert que la plupart d'entre eux lisent nativement. `CLAUDE.md` (voir ce fichier, juste à côté de celui-ci) reste un simple import de celui-ci, auquel s'ajoutent les instructions propres à Claude Code.

**Tant que les documents ci-dessus sont encore des questions ouvertes**, n'écrivez pas ce fichier.

**Pour les remplir** : collez le prompt de `STARTER_PROMPT.md` dans votre agent — fonctionne avec n'importe quel outil. Si vous utilisez Claude Code, la compétence `.claude/skills/bootstrap-project-docs/SKILL.md` fait la même chose en plus détaillé et se charge automatiquement ; les autres outils ont besoin du prompt manuel, car la découverte automatique de `.claude/skills/` n'est pas garantie en dehors de Claude Code.

**Quand vous serez prêt à l'écrire**, visez moins de ~300 lignes, et pour chaque ligne posez-vous la question : *« est-ce que supprimer cette ligne provoquerait une action erronée ? »* Si non, coupez-la ou transformez-la en renvoi.

Contenu attendu, une fois construit :
1. Ce qu'est ce projet (2-3 phrases) — un renvoi vers `PRD.md`, pas une copie
2. La carte des dossiers
3. Un renvoi vers la pile technique (`SOLUTION_DESIGN.md` §5), pas un tableau recopié
4. Les conventions propres à ce projet, y compris les conventions de nommage (voir plus bas)
5. Les contraintes de confidentialité, s'il y en a
6. L'ordre de lecture pour une première session (chemin de reprise rapide contre orientation complète)
7. La section des renvois — quel document est canonique pour quoi, jamais son contenu réinjecté ici, **et où va une règle quand un travail en produit une** (voir plus bas)

## Où vit une règle — la section qui manque à la plupart des projets

C'est celle, parmi les suivantes, qui a été ajoutée après que les choses ont mal tourné sur le projet d'origine, et elle vaut d'être inscrite dans votre `AGENTS.md` dès le premier jour plutôt qu'après.

**Une règle ne vit jamais uniquement dans une revue, et une revue n'est jamais une lecture obligatoire pour faire le travail.** Une revue est le *compte rendu* : ce qui était cru, la preuve que c'était faux, ce qui a changé. La **règle** qui en est sortie appartient au document qui possède les règles de ce genre, et elle y est déplacée avant que le travail qui l'a produite ne soit déclaré terminé. La revue garde le raisonnement et peut être citée depuis le nouveau foyer de la règle. Rien ne pointe dans l'autre sens.

Écrivez le tableau sortant dans votre propre section de renvois — la colonne de gauche est le genre de chose que se révèle être un constat, celle de droite le document dont vous avez déjà décidé qu'il en est propriétaire :

```markdown
| ce que le constat s'est révélé être | où va la règle |
|---|---|
| ce qu'est le produit, ou pour qui il est          | PRD.md |
| un niveau de qualité, un risque, une dépendance   | NFR.md |
| une décision ou une contrainte d'architecture     | SOLUTION_DESIGN.md, sous forme d'ADR |
| notre façon de travailler, ou ce que « terminé » veut dire | PROJECT_WORKFLOW.md |
| comment un Workstream se comporte / est construit | sa paire de specs fonctionnelle / technique |
| ce que veut dire un mot                           | GLOSSARY.md |
| quelque chose qu'aucune session ne doit rater     | ce fichier |
| une pratique transposable à un autre projet       | learnings/ |
| rien au-delà de la correction elle-même           | cela reste dans la revue, qui est alors complète |
```

**N'autorisez qu'une seule exception, et bornez-la** : le travail en cours. Tant qu'un Epic est ouvert, ses règles et ses questions ouvertes vivent dans un unique fichier — `project-docs/execution/epic-NNN-*/epic-NNN-refinement.md` — **nommé depuis `EPIC_EXECUTION.md`, pour qu'il y ait un seul endroit à regarder plutôt qu'un dossier à fouiller.** À la clôture, elles déménagent, et un Epic qui se clôt en laissant des règles dans ce fichier ne s'est pas clos.

**L'échec que cela évite**, pris sur le projet d'origine, parce que la version abstraite ne porte pas : une contrainte consignée comme sous-section `###` d'une revue a été citée six fois en une seule session comme fondement de modifications dans quatre fichiers source. Le propriétaire du projet est allé la chercher — PRD, workflow, conception de la solution, NFR, plan, suivi d'exécution — et elle n'était dans aucun d'eux. L'agent appliquait une règle que l'humain ne pouvait pas auditer. Ce n'est pas un échec de recherche, c'est un échec de structure, et le correctif est un tableau comme celui ci-dessus, plus la discipline de l'appliquer quand un travail s'achève.

## Deux conventions documentaires à adopter telles quelles

**Numérotez les dossiers dont les fichiers forment un historique : `NN-<nom>.md`.** `reviews/` et `learnings/` en font partie. Le numéro est l'ordre dans lequel le fichier a été écrit, **attribué une fois et jamais réattribué** — une insertion tardive prend le numéro suivant, car une citation dans un vieux message de commit doit continuer de pointer vers le même document. Trier par sujet un enregistrement de l'évolution d'une compréhension n'apprend rien.

**Mettez `created` et `updated` en frontmatter YAML sur chaque fichier markdown, en UTC :**

```yaml
---
created: 2026-09-08T20:21:51Z
updated: 2026-09-11T14:31:03Z
---
```

ISO-8601 complet avec `Z`, jamais un décalage local. **Ne maintenez pas `updated` à la main** — `.githooks/pre-commit`, dans ce kit, l'estampille sur chaque fichier markdown indexé, à activer une fois par clone avec `git config core.hooksPath .githooks`. Une date tenue à la main est une seconde copie de quelque chose que git possède déjà, et elle devient obsolète dès la première semaine chargée. Le hook refuse d'estampiller un fichier comportant des modifications non indexées plutôt que de les emporter dans votre commit. **Il a besoin de Python 3.8+ dans le `PATH`** — il essaie `python3`, `python`, puis `py` — et s'il n'en trouve aucun il avertit et laisse passer le commit, parce qu'un horodatage manquant est cosmétique et qu'un commit impossible à faire ne l'est pas.

## Conventions de nommage — la partie de « Conventions » qui mérite sa propre section

Tout projet finit avec de vraies règles de nommage : la casse des composants et des fichiers, la façon de nommer les booléens, la convention de fuseau horaire appliquée aux horodatages, la façon de nommer les dossiers de service. Elles dépendent réellement du projet et du langage, donc ce qui appartient à *ce* fichier est la version courte plus un renvoi.

**Si vous utilisez la pile recommandée par le kit, les tableaux sont déjà écrits** : `project-docs/_ARCHITECTURE_EXPLAINED.md` partie 4 les porte pour Python et pour TypeScript/React, avec la règle d'horodatage et les règles de nommage des documents. Copiez les lignes qui s'appliquent, ou renvoyez d'ici vers ce document — ne maintenez pas deux copies.

**Si vous ne l'utilisez pas**, ou dès l'instant où votre projet a besoin d'une règle que ce document n'a pas, voici le **processus** qui a produit un bon tableau sur le projet d'origine dont ce kit a été extrait :

1. **Énoncez explicitement la convention de référence, par langage et par couche, dès l'instant où ce langage ou cette couche existe** — ne la laissez pas implicite ni « ce que le premier fichier a fait par hasard ». Au minimum : la casse de chaque sorte d'identifiant (fichiers, composants et classes, variables et fonctions, constantes, booléens), et toute règle non négociable valable pour tout le projet (par exemple une règle de fuseau pour chaque horodatage stocké, un préfixe obligatoire pour les noms de booléens).
2. **C'est la référence confirmée, pas une référence spéculative** — consignez les conventions une fois qu'elles sont réellement décidées ou observées, pas inventées en avance sur du code réel qui en aurait besoin.
3. **Étendez-la ici dès qu'une correction réelle se produit, n'inventez pas de règles en avance sur le code qui en aurait besoin.** La première fois qu'une erreur de nommage est attrapée (un composant nommé de façon incohérente, un horodatage stocké en heure locale au lieu d'UTC, un booléen sans préfixe `is` / `has` / `can`), cela devient immédiatement une nouvelle ligne de cette section — et non un correctif isolé laissé sans documentation, ni une règle généralisée avant d'avoir réellement été nécessaire deux fois.
4. **Nommage des dossiers de service ou de module** (dès qu'un projet se scinde en plus d'une pièce exécutée indépendamment) : choisissez une seule convention de séparateur et de casse (par exemple toujours `<acteur>-<service>` avec tirets, jamais concaténé, jamais imbriqué sous un parent commun) et énoncez-la ici explicitement — voir la section de conventions de nommage de `project-docs/learnings/01-documentation-structure-template.md` pour l'équivalent au niveau de la couche documentaire de cette même idée (`WS-NN`, `epic-NNN-name`, `US-NNN`), déjà générique et qu'il n'y a pas à re-dériver.

Un exemple travaillé de la *forme* que cette section devrait prendre (et non des valeurs à copier — écrivez les vôtres, par langage réellement employé) :

```markdown
**Conventions de nommage :**
- **<Langage/couche A> :** <casse des fichiers et des classes> ; <casse des
  variables et des fonctions> ; booléens préfixés `is` / `has` / `can` /
  `should` ; vraies constantes en `UPPER_SNAKE_CASE`.
- **<Langage/couche B> :** <le guide de style standard du langage, nommé
  explicitement> ; toute déviation propre au projet énoncée ici.
- **Dossiers de service :** `<acteur>-<service>`, toujours avec des tirets,
  jamais concaténé, à plat à la racine du dépôt.

Ceci est la référence confirmée par langage ; étendez-la ici dès qu'une
correction réelle se produit, n'inventez pas de règles en avance sur le
code qui en aurait besoin.
```

## Orchestration multi-agents & Squad DevOps

**Règle :** l'agent écrit, le pipeline vérifie, l'humain décide. Schéma, casquettes humaines, rôles et portes : `project-docs/ORCHESTRATION.md`.

- **Squad humaine (3–4 étudiants) :** casquettes croisées (*Pipeline & Métriques*, *Infra & Déploiement*, *SecOps & Observabilité*, *App & Contrats*). Zéro auto-merge : toute PR est approuvée par un coéquipier. Contrats figés avant de paralléliser sur des branches `feature/US-NNN` distinctes.
- **La session principale est l'orchestrateur** (skill `orchestrer`). Elle ne code pas : elle délègue aux sous-agents de `.claude/agents/` — `dev`, `pipeline`, `infra` (écriture), `secu`, `reviewer` (lecture seule).
- **Toute délégation est un BRIEF écrit, tout retour contient une PREUVE** (commande + sortie). Format : `ORCHESTRATION.md` §4. Un retour sans preuve est renvoyé.
- **Parcours proportionné** : léger pour les changements localisés sans impact métier, données, API, sécurité, CI ou infra ; complet pour les changements à risque (`ORCHESTRATION.md` §4 bis).
- **Ordre des agents selon les dépendances** : les auteurs ne modifient pas simultanément le même périmètre ; `secu` et `reviewer` interviennent quand leur domaine est concerné.
- **Repère de 3 allers-retours**, puis diagnostic et escalade si la tâche reste bloquée ; pas de quota mécanique.
- **Portes humaines** (jamais un agent) : décision produit, merge par un pair, validation de production, application d'infrastructure réelle. Les réglages `.claude/settings.json` ne valent que pour Claude Code ; protections GitHub à configurer séparément.
- **Pipeline** : `project-docs/PIPELINE.md` ; cible projet prévue : Docker Compose et PostgreSQL réel en CI. N'inventer aucun seuil non décidé. Toute étape suit le skill `pipeline-stage`.
- **Indicateurs** : `project-docs/METRICS.md` + `scripts/devops_metrics.py` (équivalent DevOps du score CRAP).
- **Infrastructure** : `project-docs/DEPLOYMENT_ARCHITECTURE.md` ; tout changement réel suit le skill `infra-change`.
- **Le parcours complet est consigné** dans `project-docs/orchestration-log/` ; les changements légers ne nécessitent pas un journal complet sauf décision ou apprentissage utile.

| ce que le constat s'est révélé être | où va la règle |
|---|---|
| un agent se trompe toujours de la même façon | `.claude/agents/<agent>.md` |
| une règle de coordination entre humains ou agents | `ORCHESTRATION.md` §2 bis / §6 |
| une porte ou une étape du pipeline | `PIPELINE.md` (+ ADR si une porte change) |
| un indicateur ou seuil DORA/CI | `METRICS.md` + `NFR.md` |
| un choix d'hébergement, de réseau, d'outil d'infra | `DEPLOYMENT_ARCHITECTURE.md` (+ ADR) |

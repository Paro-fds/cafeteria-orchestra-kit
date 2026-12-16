---
created: 2026-09-08T17:38:40Z
updated: 2026-12-16T14:23:49Z
---

# Project Init Kit

Une structure de départ orientée documentation pour un nouveau projet logiciel, construite selon le **développement piloté par la spécification** (Specification-Driven Development, SDD) : on documente le contexte *avant* d'écrire du code, plutôt que de l'improviser en pleine conversation avec un agent.

> **Ce dossier est autonome.** Tout ce qu'il faut pour comprendre et utiliser cette structure s'y trouve — rien à aller chercher ailleurs. Copiez-le tel quel dans l'espace de travail de votre propre projet.

## Installation, en quatre commandes

```bash
# depuis l'intérieur de votre nouveau répertoire de projet, vide
cp -r /chemin/vers/project-init-kit-fr/. .   # le /. final est ce qui copie .claude et .githooks
git init                                  # si ce n'est pas déjà fait
git config core.hooksPath .githooks       # estampille `updated:` à chaque commit de markdown
rm -rf project-init-kit-fr                # si vous avez copié le dossier plutôt que son contenu
```

**Le `/.` final est toute l'astuce, et se tromper là-dessus est la façon la plus courante dont cette étape échoue en silence.** `cp -r project-init-kit-fr/ .` ignore les dossiers commençant par un point sur la plupart des systèmes : vous perdez donc `.claude/` (toutes les compétences) et `.githooks/` (l'estampillage des dates) — et rien ne vous le signale. Sous Windows, copier depuis l'Explorateur exige d'avoir d'abord activé *Afficher les fichiers cachés*.

**Vérifiez que ça a marché :** `ls -a` doit faire apparaître `.claude`, `.githooks` et `.gitignore`. Dans Claude Code, `/help` doit lister les compétences ci-dessous.

**Le hook a besoin de Python 3.8 ou plus récent dans votre `PATH`, et il vous le dira s'il n'en trouve pas.** Il cherche `python3`, puis `python`, puis `py` — parce que sur un macOS d'origine seul `python3` existe, et que sous Windows un `python` nu est souvent le stub du Microsoft Store, qui se résout et ne fait rien. **S'il n'en trouve aucun, il affiche un avertissement et laisse passer le commit** : un interpréteur manquant vous coûte un horodatage, jamais un commit. Vous pouvez retirer le hook complètement avec `git config --unset core.hooksPath`.

**Attendez-vous à ce que votre premier commit réestampille tous les documents du kit.** Le hook estampille `updated:` sur tout le markdown indexé, et votre premier commit indexe l'ensemble — une trentaine de fichiers reçoivent donc la date du jour, y compris ceux que vous n'avez pas touchés. C'est le hook qui fonctionne, pas une erreur, et à partir du deuxième commit seul ce que vous avez réellement modifié bouge. Si vous voulez distinguer votre travail de celui du kit, faites ce premier commit seul, avant d'écrire quoi que ce soit.

Lisez ensuite `project-docs/_ARCHITECTURE_EXPLAINED.md`, puis collez `STARTER_PROMPT.md` dans votre agent.

## Pourquoi ce kit existe

La plupart des projets assistés par agent dérivent parce qu'on donne à l'agent le produit entier en une seule conversation, re-dérivée de zéro à chaque session. Ce kit fait le pari inverse : un ensemble restreint et ordonné de documents qui donnent à un agent le bon contexte au bon moment, pour qu'une session commence productive au lieu de ré-expliquer le produit chaque fois.

Il capture aussi un véritable motif d'architecture (une structure backend en couches — voir `project-docs/learnings/03-backend-layered-architecture-template.md`) qui vaut d'être réutilisé sur n'importe quel nouveau service backend, et non documenté une fois puis oublié.

## Ce que contient ce kit

```text
project-init-kit-fr/
├── README.md                        <- ce fichier
├── STARTER_PROMPT.md                <- le prompt à coller dans votre agent pour commencer
├── AGENTS.md / CLAUDE.md            <- construits en dernier : un résumé dérivé de tout le reste
├── project-docs/                    <- TOUS les documents sur la construction du projet
│   ├── _ARCHITECTURE_EXPLAINED.md   <- 0. À LIRE d'abord — comment le code est découpé, et pourquoi
│   ├── PRD.md                       <- 1. à remplir en premier
│   ├── NFR.md                       <- 2.
│   ├── SOLUTION_DESIGN.md           <- 3.
│   ├── PLAN.md                      <- 4.
│   ├── GLOSSARY.md                  <- 5. finalisé en dernier
│   ├── PROJECT_WORKFLOW.md          <- 6. quel document toucher, et quand
│   ├── templates/user-story.md      <- à copier pour chaque user story
│   ├── execution/
│   │   ├── EPIC_EXECUTION.md        <- le suivi, qui se remplit au fil du travail
│   │   └── epic-NNN-slug/           <- un dossier par Epic, contenant ses fichiers US-NNN.md
│   ├── functional-specs/README.md   <- pas de modèle figé, écrit quand un comportement réel existe
│   ├── technical-specs/README.md    <- idem, côté implémentation
│   ├── reviews/README.md            <- ce que vous croyiez et qui s'est révélé faux
│   ├── learnings/README.md          <- les pratiques transposables à votre prochain projet
│   │   └── 01-, 02-, 03-*.md        <- trois exemples travaillés, livrés ; les vôtres commencent à 04
│   └── exploration/                 <- recherche brute, gardée telle quelle, jamais citée comme décidée
├── .gitignore                       <- livré avec le kit, pour que `git add -A` soit sûr
│                                       dès la première commande. `.env` y figure
├── .githooks/                       <- pre-commit, estampille `updated:` sur le markdown indexé
│                                       à activer une fois : git config core.hooksPath .githooks
│                                       exige Python 3.8+ ; avertit et laisse passer le
│                                       commit s'il n'en trouve aucun
└── .claude/skills/                  <- les compétences Claude Code exécutables, voir plus bas
    ├── bootstrap-project-docs/      <- le prompt de démarrage, sous forme de compétence
    ├── user-story/                  <- créer / affiner / mettre à jour / supprimer une user story
    ├── epic/                        <- créer / affiner / clôturer un Epic
    ├── get-work-status/             <- un état « où en sommes-nous », en lecture seule
    ├── check-project-docs/          <- audite les documents fondateurs à la recherche de dérive
    ├── document-learning/           <- rédige un fichier project-docs/learnings/
    ├── prepare-compact/             <- fait des fichiers committés une passation suffisante
    ├── scaffold-backend-service/    <- génère la structure d'un nouveau service backend (+ 12 gabarits)
    └── scaffold-frontend-app/       <- génère la structure d'un frontend React + TypeScript
```

## La seule règle que cette organisation impose

**`project-docs/` contient tous les documents qui parlent de *construire* le projet, et rien qui *soit* le produit.** La racine du dépôt ne garde que ce qu'une première session doit lire sans qu'on le lui dise : `README.md`, `AGENTS.md`, `CLAUDE.md`.

Ce découpage vaut plus qu'il n'y paraît, et il n'a été installé sur le projet d'origine qu'après que son absence a provoqué un échec réel : documents produit, documents de processus, matériel pédagogique, comptes rendus de revue, outillage et ce kit partageaient une même racine et un unique dossier fourre-tout, sans règle disant lequel était lequel. Une session a alors demandé ce qu'impliquait la clôture d'un Epic, n'a rien trouvé, et **a proposé d'inventer une procédure qui existait déjà** deux dossiers plus loin. Ce n'est pas un échec de recherche, c'est un échec de structure — et c'est le genre qui s'aggrave en silence, parce que tout continue de fonctionner : c'est seulement introuvable.

**`project-docs/` est aussi le nom employé par le projet d'origine, et le conserver vaut plus qu'il n'y paraît.** Ce projet avait nommé le dossier d'après lui-même — un mot de la langue de son auteur — pour exactement la raison qui pourrait vous tenter de faire pareil : un dossier nommé d'après le projet se lit comme une signature, et un dossier nommé `docs` se lit comme négligeable.

Il a été renommé quand même, et la raison vaut un paragraphe avant que vous ne décidiez. Un nom qu'il faut expliquer ne peut pas remplir la première fonction d'un dossier, qui est de dire à un inconnu ce qu'il contient. Et dès l'instant où le kit et le projet dont il vient partagent un nom, **chaque chemin de chaque document se transpose de l'un à l'autre sans modification** — il n'y a rien à traduire, donc rien qui puisse dériver. Cela a compté ici : une version antérieure de ce kit livrait une organisation de dossiers tandis que les compétences embarquées à l'intérieur en supposaient une autre, et la moitié qui se trompait était celle qu'un étudiant lit en premier.

Renommez-le donc si vous avez une raison. Si vous le faites, lancez un `grep` sur `project-docs/` et corrigez les renvois — quelques dizaines, tous en markdown — en sachant que vous assumez la traduction que le nom partagé supprimait.

**Pas de point en tête**, quel que soit le nom choisi. `.project-docs` serait masqué par `ls`, par l'Explorateur, par la plupart des arborescences d'éditeurs et par beaucoup d'outils de recherche. `.claude/` porte un point parce qu'une machine en est propriétaire ; ces documents-ci sont pour un humain.

## Les compétences, et à quoi sert chacune

Ce sont des [compétences Claude Code](https://code.claude.com/docs/en/skills) — elles se chargent automatiquement quand leur description correspond à ce qui est demandé, ou s'invoquent par leur nom. Toutes les neuf supposent les conventions de documents et de user stories de ce kit.

Elles ont été extraites de l'installation de travail d'un projet réel, puis génériquisées : vocabulaire, précédents et constats propres à ce projet retirés, et des espaces réservés de la forme `[OWNER]/[REPO]` laissés partout où elles touchent à GitHub. **Ce qui subsiste, c'est la procédure et sa raison d'être** — là où une compétence dit *c'est l'étape qui échoue le plus souvent*, il s'agit d'un échec que quelqu'un a réellement vécu, pas d'une hypothèse.

| Compétence | Pour... |
|---|---|
| `bootstrap-project-docs` | Vous interroger section par section pour remplir `PRD.md` → `NFR.md` → `SOLUTION_DESIGN.md` → `PLAN.md` → `GLOSSARY.md` → `PROJECT_WORKFLOW.md`. Même rôle que `STARTER_PROMPT.md`, en se chargeant automatiquement. |
| `user-story` | Créer un nouveau `US-NNN.md` (+ une issue GitHub), en **affiner** un avant de le construire, en mettre un à jour, ou en supprimer un — l'unité de travail du quotidien. |
| `epic` | Créer un nouvel Epic, en affiner un avant que ses user stories ne soient écrites, ou en clôturer un (consolidation : document de clôture, paire de spécifications fonctionnelle + technique, contrôle d'obsolescence, fermeture du Milestone). |
| `get-work-status` | Un état « où en sommes-nous » en lecture seule : Epic courant, dernière user story terminée, prochaine à construire, points non résolus de la dernière session. |
| `check-project-docs` | Auditer `PRD.md` / `NFR.md` / `SOLUTION_DESIGN.md` / `CLAUDE.md` / `GLOSSARY.md` face à ce qui a réellement été construit, et repérer les termes abandonnés qui reviennent. Ne fait que des rapports, ne modifie jamais tout seul. |
| `document-learning` | Écrire ou mettre à jour un fichier `project-docs/learnings/` correctement — en vérifiant d'abord qu'il s'agit bien d'un *apprentissage* et non d'une revue, et en y incluant les échecs réels plutôt que seulement le résultat propre. |
| `prepare-compact` | Pousser le vrai travail de la session dans les fichiers de user story, de suivi et de revue, puis vérifier que le chemin de reprise documenté nomme toujours la prochaine action — pour que l'arbre committé *soit* la passation. N'écrit aucun fichier de passation et ne lance pas `/compact`. |
| `scaffold-backend-service` | Poser la structure de dossiers et le code d'amorçage d'un nouveau service FastAPI + SQLAlchemy, avec l'architecture en couches de `_ARCHITECTURE_EXPLAINED.md` partie 1. Exige que les documents du projet existent déjà. |
| `scaffold-frontend-app` | Poser un frontend React + TypeScript + Vite sur Feature-Sliced Design, avec Tailwind, React Router, TanStack Query, Zustand, le linter d'architecture Steiger et Vitest câblés — et le linter *prouvé* capable d'échouer sur une violation avant de déclarer un succès. Même précondition. |

**Deux des neuf génèrent du code plutôt que des documents** — `scaffold-backend-service` et `scaffold-frontend-app` — et toutes deux refusent de s'exécuter tant que les documents n'existent pas. Ce refus est précisément le point : générer la structure d'abord, c'est choisir ses couches avant de connaître son domaine.

**Réglage unique** : `user-story` et `epic` font référence à `[OWNER]/[REPO]` et, si vous utilisez un tableau GitHub Projects, à `[TRACKER_PROJECT_NUMBER]` / `[Tracker Project Name]` — ouvrez ces deux fichiers une fois et renseignez vos vraies valeurs (ou adaptez les étapes propres à GitHub à l'outil de suivi que vous utilisez, conformément à `project-docs/PROJECT_WORKFLOW.md` § Work Tracking). **`CLAUDE.md` porte cette décision**, pour qu'elle soit prise une seule fois et au bon endroit.

**Pourquoi la *documentation* a cette forme** : `project-docs/learnings/01-documentation-structure-template.md` (méthodologie complète, conventions de nommage) et son annexe `02-document-section-reflection-questions.md` (les questions de réflexion section par section, les mêmes que celles déjà intégrées dans chaque document ci-dessus).

**Pourquoi le *code* a cette forme** : `project-docs/_ARCHITECTURE_EXPLAINED.md` — un **backend en couches**, du N-Layer, dont la partie 2 est précise sur la différence avec la Clean Architecture — avec **Feature-Sliced Design** côté frontend, la règle unique derrière chacun des deux, les conventions de nommage, la pile technique recommandée pour les deux moitiés, et une bibliographie vérifiée pour aller plus loin. `03-backend-layered-architecture-template.md` porte le raisonnement long du backend.

Ces trois apprentissages sont livrés comme des **exemples travaillés de la forme**, ce qui explique qu'ils soient numérotés `01`–`03` et que les vôtres commencent à `04`.

## L'ordre dans lequel on remplit — pas l'ordre alphabétique

```text
PRD.md                   <- quoi, pour qui, pourquoi — LE PREMIER document, ne dépend de rien
       ↓
NFR.md                   <- quel niveau de qualité (peut avancer en parallèle du PRD)
       ↓
SOLUTION_DESIGN.md        <- comment c'est construit, en quels Workstreams
       ↓
PLAN.md                   <- dans quel ordre, regroupé en quels Epics
       ↓
GLOSSARY.md               <- le vocabulaire — commence dès qu'un premier PRD existe, FINALISÉ en dernier
       ↓
project-docs/PROJECT_WORKFLOW.md  <- quel document toucher, et quand
```

`_ARCHITECTURE_EXPLAINED.md` n'est pas dans cette séquence parce que **vous ne le remplissez pas — vous le lisez, puis vous décidez.** Il contient déjà des réponses. Ce qu'il vous demande, c'est d'accepter ou de remplacer chacune délibérément, et de consigner votre choix dans `SOLUTION_DESIGN.md` §5, là où vit le reste de votre architecture.

**Pourquoi le glossaire n'est pas premier, contre l'intuition** : sans savoir encore ce qu'est le produit, vous ne savez pas quel vocabulaire mérite une entrée. Le glossaire peut commencer à se remplir dès qu'un premier brouillon de PRD existe, mais il ne se finalise qu'une fois `PLAN.md` terminé — c'est là qu'il y a assez de matière pour savoir vraiment ce qu'est le produit. Sa section « Workstream, Epic et Milestone » est l'exception : générique, indépendante du produit, déjà remplie dès le premier jour.

`AGENTS.md` / `CLAUDE.md` et tout ce qui se trouve sous `project-docs/execution/`, `functional-specs/`, `technical-specs/` et `reviews/` **ne se remplissent pas maintenant** : `AGENTS.md` / `CLAUDE.md` sont le résumé *dérivé* de tout le reste et se construisent en dernier ; le reste se remplit quand il y a du travail réel à consigner, pas avant.

## Essayez le PRD sans agent, d'abord

**Pour `PRD.md` en particulier** : avant même d'ouvrir un agent, prenez le temps de répondre vous-même aux questions de réflexion — sur papier, dans un brouillon, ou directement dans le fichier. Ce n'est pas une formalité : c'est tout l'intérêt de l'exercice. Un agent peut aider à *formaliser* une réponse que vous avez déjà en tête, mais si vous lui demandez de fournir la réponse à votre place, vous sautez précisément la compétence que ce document sert à construire : votre propre capacité à réfléchir et à planifier la chose que vous bâtissez.

Une fois que le PRD est véritablement votre pensée, appuyez-vous davantage sur l'agent pour les documents suivants (`NFR.md`, `SOLUTION_DESIGN.md`, `PLAN.md`…) — cette aide est plus légitime quand la réflexion fondatrice est déjà faite, sur le document qui définit ce que vous construisez.

## Remplir les documents avec un agent

Copiez le prompt de **`STARTER_PROMPT.md`** dans votre agent (fonctionne avec n'importe quel outil — Claude Code ou tout autre outil de codage agentique). Il conduit l'agent à poser les questions de chaque document, une section à la fois, dans le bon ordre, sans jamais inventer de réponse à votre place. Si vous utilisez Claude Code, la compétence `.claude/skills/bootstrap-project-docs/SKILL.md` fait la même chose et se charge automatiquement.

---
created: 2026-09-08T17:38:40Z
updated: 2026-12-21T14:20:10Z
---

# AGENTS.md — Cafétéria Fédérée

> Chargé à chaque session : chaque ligne coûte des tokens à chaque fois. N'ajouter une ligne que si son absence provoquerait une erreur ; sinon, un renvoi suffit.

## 1. Le projet

Plateforme commune aux cafétérias de l'Université d'État d'Haïti : les étudiants consultent les menus et commandent, chaque gérant gère ses cafétérias, la direction voit les statistiques. Le développement repart de zéro dans ce dépôt. Détails : `project-docs/PRD.md`.

## 2. Carte des dossiers

| Chemin | Contenu |
|---|---|
| `backend/`, `frontend/` | l'application ; créés par US-013 et US-014, absents tant que leurs PR ne sont pas fusionnées |
| `infra/`, `docker-compose.yml` | conteneurs et scripts de base de données |
| `project-docs/` | documents de référence |
| `project-docs/execution/` | suivi : `EPIC_EXECUTION.md`, un dossier par Epic, un fichier par story |
| `project-docs/orchestration-log/` | journal des sessions d'orchestration |
| `.claude/agents/`, `.claude/skills/` | rôles et procédures |

Pile technique : `project-docs/SOLUTION_DESIGN.md` §5.

## 3. Ordre de lecture

- **Reprise rapide :** `EPIC_EXECUTION.md`, puis le fichier d'affinage de l'Epic en cours, puis la story concernée. S'arrêter là.
- **Au besoin seulement :** la section utile de `SOLUTION_DESIGN.md`, `NFR.md`, `PIPELINE.md` ou `DEPLOYMENT_ARCHITECTURE.md`.
- **Jamais en entier :** `project-docs/_ARCHITECTURE_EXPLAINED.md` (environ 60 Ko). Chercher le titre, lire la section.

## 4. Conventions

- Prose en français ; chemins, noms de fichiers et identifiants de code en anglais.
- Nommage Python et TypeScript : `_ARCHITECTURE_EXPLAINED.md` partie 4.
- Chaque fichier markdown porte `created` et `updated` en frontmatter, en UTC. Le hook `.githooks/pre-commit` tient `updated` à jour ; l'activer une fois par clone avec `git config core.hooksPath .githooks`.
- `reviews/`, `learnings/` et `orchestration-log/` sont numérotés dans l'ordre d'écriture. Un numéro n'est jamais réattribué.
- Aucun secret, ni adresse, port ou compte de serveur dans le dépôt : il est public.

## 5. Où vit une règle

Une revue ou un journal raconte ; la règle qui en sort va dans le document qui la possède, avant de déclarer le travail terminé. Seule exception : tant qu'un Epic est ouvert, ses règles vivent dans son fichier `epic-NNN-refinement.md`, et elles en sortent à la clôture.

| Le constat porte sur… | La règle va dans… |
|---|---|
| le produit ou ses utilisateurs | `PRD.md` |
| un niveau de qualité, un risque, une dépendance | `NFR.md` |
| une décision d'architecture | `SOLUTION_DESIGN.md` §14 (ADR) |
| la façon de travailler, le sens de « terminé » | `PROJECT_WORKFLOW.md` |
| un Workstream | ses spécifications fonctionnelle et technique |
| le sens d'un mot | `GLOSSARY.md` |
| une erreur répétée d'un agent | `.claude/agents/<agent>.md` |
| la coordination entre humains ou agents | `ORCHESTRATION.md` §2 bis ou §6 |
| une étape ou une porte du pipeline | `PIPELINE.md` (+ ADR si une porte change) |
| un indicateur ou un seuil | `METRICS.md` et `NFR.md` |
| l'hébergement, le réseau, un outil d'infra | `DEPLOYMENT_ARCHITECTURE.md` (+ ADR) |
| une pratique transposable à un autre projet | `learnings/` |
| ce qu'aucune session ne doit rater | ce fichier |

## 6. Orchestration

**L'agent écrit, le pipeline vérifie, l'humain décide.** Procédure : skill `orchestrer`. Règles : `project-docs/ORCHESTRATION.md`, à lire par section.

- La session principale orchestre et ne code pas. Elle délègue à `dev`, `pipeline`, `infra` (écriture), `secu` et `reviewer` (lecture seule).
- Toute délégation est un BRIEF écrit ; tout retour contient une PREUVE (commande et sortie).
- Prendre le parcours le moins cher qui couvre le risque : léger, standard ou complet (§4 bis).
- **Budget : 6 passages d'agents par story.** Au-delà, demander à l'humain (§4 ter).
- Réservés aux humains : décision produit, fusion par un pair, mise en production, changement d'infrastructure réelle.
- N'inventer aucun seuil de qualité. Une étape de pipeline suit le skill `pipeline-stage` ; un changement d'infra suit `infra-change`.

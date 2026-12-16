---
name: pipeline-stage
description: Ajouter ou modifier une étape (job ou step) du pipeline CI/CD de la Cafétéria Fédérée avec sa porte de qualité, sa preuve d'échec et sa documentation dans PIPELINE.md. À utiliser quand on ajoute un test, un scan de sécurité, une analyse de qualité, un déploiement vers un environnement, un smoke test ou un rollback au pipeline.
created: 2026-11-23T12:00:00Z
updated: 2026-12-16T14:23:49Z
---

# Skill Étape de pipeline

Une étape de pipeline n'existe que si l'on peut répondre à quatre questions. Ce skill les fait poser **avant** d'écrire le YAML.

## 1. Les quatre questions

| Question | Exemple (scan de secrets) |
|---|---|
| **Qu'est-ce qu'elle vérifie ou produit ?** | aucun secret dans l'historique Git |
| **Qu'est-ce qui la rend rouge ?** | gitleaks trouve une règle, code de sortie ≠ 0 |
| **Que bloque-t-elle quand elle est rouge ?** | le merge (status check obligatoire sur `develop` et `main`) |
| **Quand tourne-t-elle, et combien de temps ?** | chaque push et PR, ~20 s |

Si une étape ne bloque rien, ce n'est pas une porte : c'est un rapport. C'est légitime, mais il faut l'écrire comme tel dans `PIPELINE.md`.

## 2. Où la placer

- **Fail fast** : les étapes rapides et souvent rouges d'abord (lint, secrets, tests unitaires), les lentes après (intégration, image, scan d'image).
- **Indépendantes → jobs parallèles**, liés par `needs:` seulement s'il y a une vraie dépendance (un déploiement `needs` le build ET les scans).
- **Déploiement** : uniquement à partir de l'artefact déjà construit (`actions/download-artifact`), dans un `environment:` GitHub (`staging`, `production`).

## 3. Écrire

- Déléguer à l'agent `pipeline` avec un brief qui contient les réponses du §1.
- `permissions:` minimales sur le job, secrets via `${{ secrets.X }}` seulement.

## 4. Prouver qu'elle sait échouer — l'étape qu'on saute toujours

Si l'équipe demande une preuve d'échec pour une porte déjà décidée, utiliser une branche jetable `test/<etape>-rouge` :
- introduire volontairement un défaut contrôlé dans un environnement/dépôt de test approprié ;
- conserver le résultat rouge et vérifier la règle de blocage ;
- supprimer ensuite la branche de test.

Un push, l'ouverture d'une PR ou la suppression d'une branche sont des actions externes : les effectuer seulement avec autorisation explicite. Ne pas injecter de secret réel ou de vulnérabilité dans un dépôt/environnement public ; employer des données de test sûres.

La preuve datée va à l'emplacement indiqué dans `PIPELINE.md` ou décidé par l'équipe. Si aucun emplacement n'existe, proposer son ajout au brief plutôt que supposer un numéro de section.

## 5. Documenter et mesurer

Dans `project-docs/PIPELINE.md` : ajouter la ligne de l'étape au tableau §2, mettre à jour le schéma §1, et si l'étape change une règle (seuil, check obligatoire), l'ADR correspondant dans `SOLUTION_DESIGN.md`.

Dans `project-docs/METRICS.md` : vérifier si l'étape impacte les indicateurs suivis et mettre à jour les consignes de mesure. Le script `devops_metrics.py` ne collecte qu'une partie des indicateurs ; ne pas l'exécuter ni présenter son résultat comme couvrant les 14 métriques sans besoin et autorisation correspondants.

Dans GitHub : *Settings → Rules* — ajouter le nom exact du job aux *required status checks* si c'est une porte.

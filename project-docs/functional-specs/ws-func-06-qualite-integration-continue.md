---
created: 2026-12-23T18:43:19Z
updated: 2026-12-23T18:43:35Z
---

# WS-06 — Qualité & Intégration continue : comportement

> **Où commence cette spécification :** elle couvre ce que l'Epic 001 a livré (US-013, US-014, US-016). Les tests applicatifs des modules WS-01 à WS-05 et le scan d'images (Trivy, epic-002) s'y ajouteront.

## Ce qu'observe un membre de l'équipe

- **Chaque PR vers `develop` ou `main` est contrôlée automatiquement** par cinq contrôles : `backend-tests`, `frontend-checks`, `pip-audit`, `npm-audit`, `gitleaks`. Ils apparaissent dans l'onglet *Checks* de la PR.
- **Un contrôle rouge bloque la fusion.** Les cinq sont obligatoires sur `develop` et `main` ; la fusion se fait par PR, sans contournement, y compris pour un administrateur.
- **Une PR correcte est verte en quelques minutes**, les cinq contrôles tournant en parallèle. Un nouveau push annule le run précédent de la même branche.

## Ce qui rend une PR rouge

| Contrôle | Rouge si… |
|---|---|
| `backend-tests` | un test du backend échoue, y compris le test d'architecture (import d'une couche interdite) ; les tests tournent sur PostgreSQL 16 |
| `frontend-checks` | `npm ci` refuse le lockfile, ou le build (TypeScript compris), le lint, le contrôle d'architecture (Steiger) ou un test échoue |
| `pip-audit` | une dépendance Python a **une** vulnérabilité connue, quelle que soit sa gravité |
| `npm-audit` | une dépendance npm a une vulnérabilité `high` ou `critical` |
| `gitleaks` | un secret apparaît **n'importe où dans l'historique**, pas seulement dans le dernier commit |

## Exceptions

- **pip-audit :** une vulnérabilité acceptée est ignorée par son identifiant, avec la raison écrite à côté, dans le workflow.
- **npm audit :** pas d'exception technique. On met à jour la dépendance ; à défaut, l'avis accepté (GHSA, raison, date) est noté dans `PIPELINE.md`, et modifier la porte passe par un ADR.
- **Aucun seuil de couverture** n'est appliqué : aucun n'est décidé (`NFR.md` § Maintenabilité).

## Règles non évidentes

- Un secret, même retiré par un commit suivant, garde la PR rouge : il reste dans l'historique. Le dépôt est public ; ne jamais tester Gitleaks avec un vrai secret.
- Le vert d'un poste local ne prouve pas le vert de la CI : les versions d'outils peuvent différer (constat E1-15, lockfile npm).

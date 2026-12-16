---
created: 2026-12-03T00:00:00Z
updated: 2026-12-16T14:23:49Z
---

# RAPPORT_TEMPLATE.md — Gabarit du rapport final (8–12 pages PDF, 9 sections)

> **Rappel :** Le rapport n'est pas une redite des fichiers de `project-docs/` : c'est le **guide de lecture** du dépôt, du pipeline, des indicateurs et de l'infrastructure. Exportez-le en **PDF (8 à 12 pages)** avant la remise.
> **Sécurité :** N'écrivez **jamais** de mot de passe, jeton ou clé privée dans le rapport (y compris pour des comptes de démonstration).

---

## 1. Carte du livrable *(1 page max, liens cliquables)*
- Dépôt GitHub public, URL `staging` (HTTPS), URL `production` (HTTPS)
- Liens directs vers `PIPELINE.md`, `METRICS.md`, `METRICS_SNAPSHOT.md`, `DEPLOYMENT_ARCHITECTURE.md`, `ORCHESTRATION.md`, `orchestration-log/`
- Lien vers le GitHub Project (board) et l'onglet Actions / Deployments

## 2. Prévu vs réalisé
- Comparaison entre `PLAN.md` + `PIPELINE.md` v0 et ce qui a réellement été livré (MUST / SHOULD / COULD + étapes pipeline/infra).
- Écarts ou coupes assumés honnêtement et justifiés.

## 3. Architecture & sécurité du pipeline
- Les **3 filets de sécurité** (PR → build/retest → `/health` + rollback `N-1`), et la cible de déploiement retenue avec son ADR.
- Séparation `staging` (Continuous Deployment) vs `production` (Continuous Delivery sur approbation).
- Modèle de moindre privilège (`deploy` vs `cafeteria`, clé Ed25519, `SSH_KNOWN_HOSTS`, `sudoers`, `prod.env` en `chmod 640`, `gitleaks`).

## 4. Trois décisions difficiles (ADR)
- Pour chacune : le problème, l'alternative écartée, le choix retenu et ses conséquences (ex. stack applicative, stratégie de migration PostgreSQL face au rollback `N-1`, parité CI/Prod ou choix d'hébergement).

## 5. Ce que les reviews et incidents ont révélé
- Au moins **deux croyances fausses** tirées de `project-docs/reviews/`, avec la preuve qui les a fait tomber.
- Au moins **un incident réel** rencontré en `staging` ou lors d'un déploiement, comment il a été diagnostiqué (`journalctl`, logs Actions) et corrigé durablement.

## 6. De l'agent unique à l'orchestration d'une squad DevOps
- Comment la squad de 3–4 humains s'est réparti les casquettes DevOps et a évité le travail solitaire sur un seul PC.
- Où les agents (`dev`, `pipeline`, `infra`, `secu`, `reviewer`) ont accéléré le travail, où ils se sont trompés, **un exemple concret de retour d'agent refusé** (cité depuis `orchestration-log/`), et les règles ajoutées dans `.claude/agents/*.md` ou `ORCHESTRATION.md` §6.

## 7. Indicateurs DevOps & Preuves vérifiables
- Synthèse commentée de `scripts/devops_metrics.py` (`METRICS_SNAPSHOT.md`) :
  - Runs CI (succès vs échecs PR vs `main`), taux d'interception pré-merge, couverture + **score CRAP ≤ 30** ;
  - **4 métriques DORA** (DF, LTC, CFR, MTTR chronométré lors du rollback `cafeteria-deploy`) ;
  - Fenêtre de coupure mesurée au déploiement et dernier test de restauration `pg_dump` ;
  - Preuves datées des **6 portes vues rouges** sur branches jetables (captures dans `report/evidence/`).
- Présenter une **tendance**, pas une photo : le tableau « Journal d'évolution par jalon » de `METRICS.md` (J1 → J2 → J3 → remise), chaque valeur avec sa source cliquable et une phrase d'interprétation.

## 8. Learnings DevOps transférables
- Ce que vous referiez dès le jour 1, et ce que vous ne referiez plus dans un prochain projet DevOps avec agents.

## 9. Contributions individuelles nominatives *(base des questions STAR en soutenance)*

| Membre | Casquette(s) DevOps | Commits / PR ouvertes | PR relues et approuvées | Étapes Pipeline / Infra écrites | Sessions `/orchestrer` pilotées |
|---|---|---|---|---|---|
| Prénom Nom | | | | | |

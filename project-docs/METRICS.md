---
created: 2026-12-15
updated: 2026-12-22T18:45:42Z
sources:
  - project-docs/exploration/cahier_des_charges_dev.md
  - project-docs/exploration/cahier_des_charges_operations.md
---

# Indicateurs DevOps — Cafétéria Fédérée

Ce document distingue les indicateurs demandés dans les cahiers sources de ceux que le script actuel sait réellement calculer. Les cahiers ne fixent pas de cibles quantitatives de CI/CD, DORA, disponibilité, RPO ou RTO ; aucune cible chiffrée n'est inventée ici.

## 1. Cibles explicitement présentes dans les cahiers

| Indicateur | Cible / exigence source | Comment mesurer |
|---|---|---|
| Temps de réponse API en lecture | < 300 ms sous charge nominale | mesures répétées sur endpoints représentatifs ; charge et percentile à préciser |
| Création d'une commande | < 800 ms | mesures sous charge nominale |
| Test de disponibilité | `/health` répond après déploiement | smoke test sur TEST et production |
| Sauvegardes | quotidiennes ; exemple de rétention 14 jours ; copie hors serveur | historique des jobs et contrôle du support de copie |
| Restauration | exercice réel périodique sur une base vierge | dater, chronométrer et vérifier les données restaurées |
| Vulnérabilités | scan dépendances et images avant livraison | CI : `pip-audit` (toute vulnérabilité bloque) et `npm audit --audit-level=high` ; Trivy hors CI actuelle |
| Secrets | aucun secret dans Git ; contrôle Gitleaks | job CI `gitleaks` (historique complet) et résolution des faux positifs |
| Alertes minimales | disque bas, service indisponible > 1 min, HTTP 5xx anormaux | règles et notification à configurer |

Les valeurs **RPO/RTO, disponibilité cible, seuils de couverture/CRAP, temps de pipeline, fréquence de livraison et taux de changement défaillant** ne sont pas spécifiés dans les cahiers : à décider par l'équipe/enseignant.

## 2. Indicateurs et état de collecte

| # | Indicateur | Source / calcul attendu | Collecte actuelle |
|---|---|---|---|
| 1 | Activité CI et succès/échecs | Runs GitHub Actions par branche et conclusion | Script : partiel (runs terminés, PR et `main`) |
| 2 | Interception avant fusion | PR ayant eu un échec CI avant fusion, idéalement relié au SHA | Script : approximation par branche ; valider la corrélation avant toute conclusion |
| 3 | Santé des tests, couverture, CRAP | rapports de tests et couverture / outil CRAP | À mesurer dans la CI ; non collecté par le script |
| 4 | Feedback time CI | durée médiane d'exécution complète des checks | Script : durée des runs terminés, approximation ; `updated_at` peut inclure des délais post-run |
| 5 | Deployment Frequency | déploiements réussis par environnement et période | Script : compte GitHub Deployments ou fallback sur workflows nommés deploy ; fenêtre limitée et approximation |
| 6 | Lead time | premier commit jusqu'au déploiement réussi | Script : mesure actuellement PR créée → fusion, ce n'est pas le LTC demandé |
| 7 | Change Failure Rate | déploiements menant à échec/rollback ÷ total déploiements | Script : échecs des statuts GitHub, sans détection fiable de `/health` KO ni rollback |
| 8 | MTTR | détection panne → service rétabli | Chronométrage manuel à conserver ; non collecté par le script |
| 9 | Coupure au déploiement | sonde continue pendant déploiement | Mesure manuelle à 1 req/s ; la sonde ponctuelle du script ne mesure pas la coupure |
| 10 | RPO/RTO effectifs | âge du dernier point récupérable et durée de restauration | Mesure lors des exercices de sauvegarde ; non collectée |
| 11 | Déploiements et rollbacks | journal par environnement, résultat et retour arrière | Script : déploiements GitHub partiels ; rollbacks à journaliser séparément |
| 12 | Sécurité | secrets, CVE dépendances/images, temps de correction | résultats Gitleaks, pip-audit, Trivy ; non collectés par le script |
| 13 | Revue croisée | auteurs et approbateurs distincts des PR fusionnées | Script : partiel via l'API PR/reviews ; règles GitHub à vérifier |
| 14 | Filtrage de l'orchestrateur | retours refusés ÷ délégations consignées | Script : lecture des journaux Markdown ; dépend du respect du format |

## 3. Utilisation du script existant

`scripts/devops_metrics.py` interroge les runs Actions, PR, revues, deployments GitHub, journaux d'orchestration et sondes ponctuelles `/health`. Il fournit un état initial utile, mais **ne collecte pas automatiquement les 14 indicateurs**. Le chiffre de 14 décrit le tableau de suivi, pas les mesures effectivement produites par le script.

Avant d'utiliser ses résultats comme preuve, corriger ou documenter les limites suivantes : lien run↔PR fiable par SHA, distinction PR/main/develop, durée exacte du run, période complète de collecte, calcul LTC jusqu'au déploiement, échec de déploiement incluant santé/rollback et format des journaux d'orchestration. Les données manuelles doivent porter date, environnement, méthode et lien de preuve.

Commande indicative (les URLs et le dépôt réels restent à renseigner) :

```bash
python scripts/devops_metrics.py --repo OWNER/REPO \
  --staging-health-url https://TEST_HOST/health \
  --health-url https://PROD_HOST/health
```

Ne pas utiliser `--output` avant d'avoir choisi le fichier de sortie attendu. Les sondes `/health` sont des requêtes ponctuelles et n'écrivent pas à elles seules un snapshot de preuve exploitable.

## 4. Journal de mesure

| Date / jalon | Runs CI (succès/échec) | Latence API | Déploiements test/prod | Rollbacks / MTTR | Sauvegarde / restauration | Alertes / vulnérabilités | Source de preuve / interprétation |
|---|---|---|---|---|---|---|---|
| À compléter | | | | | | | |

Chaque mesure doit être accompagnée d'une preuve datée (run, rapport, commande, dashboard ou journal). Ne pas assimiler une valeur manquante à zéro.

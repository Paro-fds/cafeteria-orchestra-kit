---
created: 2026-12-16T14:23:49Z
updated: 2026-12-23T18:58:05Z
---

# PRD — Plateforme de Cafétéria Fédérée

**Version réécrite :** 1.2  
**Date :** 16 décembre 2026  
**Produit :** Plateforme de Cafétéria Fédérée — Université d'État d'Haïti (UEH)

> Ce document décrit le produit, ses utilisateurs, ses règles et son périmètre. Les choix d'architecture, de données, d'API et d'exploitation sont détaillés dans les cahiers des charges Développement et Opérations utilisés comme sources. Le développement repart de zéro dans ce dépôt ; l'avancement est suivi dans `execution/EPIC_EXECUTION.md`.

## 1. Résumé

L'UEH regroupe plusieurs facultés, écoles et instituts disposant de leurs propres cafétérias. Ces cafétérias gèrent leurs menus et leurs commandes de façon autonome, mais les étudiants n'ont pas de portail commun et la direction ne dispose pas de statistiques consolidées.

La plateforme fournit un point d'accès unifié pour consulter les cafétérias, leurs menus et leur disponibilité, commander à l'avance et suivre les commandes. Les gérants administrent uniquement les cafétérias qui leur sont assignées. La direction peut superviser l'activité de l'ensemble du réseau et attribuer les gérants.

Le principe produit est **fédéré** : les cafétérias conservent leur autonomie de gestion, tandis que l'université bénéficie d'une vue commune.

## 2. Problème et objectifs

| Utilisateur | Problème à résoudre | Résultat attendu |
|---|---|---|
| Étudiant | Menus, prix et disponibilités difficiles à connaître ; files d'attente ; peu de visibilité sur les autres cafétérias | Choisir où manger, consulter l'offre et commander ou réserver avant de se déplacer |
| Gérant de cafétéria | Menus et commandes gérés de manière isolée, souvent manuellement | Mettre à jour son offre et traiter sa file de commandes simplement |
| Direction UEH | Données fragmentées et absence de comparaison consolidée | Superviser les cafétérias, comparer leur activité et attribuer les gérants |

## 3. Utilisateurs et rôles

- **Étudiant (`etudiant`)** : consulte les cafétérias et les menus, commande et suit ses commandes.
- **Gérant (`admin_cafeteria`)** : gère les menus, horaires et commandes des seules cafétérias qui lui sont assignées.
- **Direction (`admin_direction`)** : consulte les statistiques consolidées et gère les affectations des gérants.

**Création des comptes :** l'inscription crée toujours un compte étudiant. Le premier compte direction est créé par un administrateur technique ; la direction promeut ensuite en gérant un compte déjà inscrit et l'affecte à ses cafétérias.

Les rôles déterminent les fonctions disponibles. L'autorisation est aussi limitée aux cafétérias affectées : masquer une action dans l'interface ne suffit pas ; l'API doit refuser toute opération non autorisée.

## 4. Portée du MVP

Le MVP comprend les capacités ci-dessous.

| Capacité | User stories |
|---|---|
| Authentification et rôles | US-11 |
| Consultation fédérée des cafétérias, statuts et menus | US-01, US-02 |
| Commande à l'avance et réservation d'un créneau limité en capacité | US-03, US-05 |
| Consultation du statut des commandes par l'étudiant | US-04 |
| Gestion des produits, menus et horaires par le gérant | US-06, US-07 |
| Traitement des commandes par le gérant | US-08 |
| Statistiques de vente d'une cafétéria | US-09 |
| Vue consolidée multi-cafétérias pour la direction | US-10 |
| Attribution d'un gérant à une cafétéria par la direction | Transversale, nécessaire à US-06 à US-09 |

### 4.1 Résumé des user stories

| ID | Besoin utilisateur |
|---|---|
| US-01 | Consulter les cafétérias fédérées et leur état d'ouverture |
| US-02 | Consulter le menu, les prix et la disponibilité d'une cafétéria |
| US-03 | Commander des produits disponibles et choisir un mode et une heure de retrait |
| US-04 | Consulter l'avancement de sa commande |
| US-05 | Réserver un créneau de retrait tant qu'il reste de la capacité |
| US-06 | Gérer les produits et leur disponibilité dans sa cafétéria |
| US-07 | Définir les horaires d'ouverture de sa cafétéria |
| US-08 | Visualiser et faire évoluer les commandes reçues |
| US-09 | Consulter les ventes et produits populaires de sa cafétéria |
| US-10 | Consulter une synthèse des cafétérias fédérées |
| US-11 | S'authentifier et accéder aux fonctions autorisées par son rôle |

## 5. Règles produit

1. **Ouverture calculée :** le statut ouvert/fermé est calculé côté serveur à partir des horaires enregistrés et de l'heure courante. Il n'est pas modifié manuellement comme source de vérité.
2. **Disponibilité à jour :** lorsqu'un produit devient indisponible, il ne peut plus être commandé et l'information visible est actualisée sans délai fonctionnel prévu.
3. **Créneaux à capacité limitée :** un créneau complet n'est plus sélectionnable. La capacité restante doit rester exacte, y compris lorsque plusieurs commandes sont tentées simultanément.
4. **Prix historique :** le prix facturé est conservé au moment de la commande ; un changement ultérieur du prix catalogue ne modifie pas une commande passée.
5. **Périmètre d'accès :** un gérant agit uniquement sur ses cafétérias assignées, y compris via l'API ou en modifiant directement une URL.
6. **Montant :** le système calcule et affiche le montant de la commande ; le paiement en ligne ne fait pas partie du MVP.
7. **Suivi de commande :** le statut est consultable par l'étudiant. Dans le MVP, il est mis à jour au rechargement de la page ; les notifications push ou e-mail en temps réel sont exclues.
8. **Consultation publique :** les cafétérias, leur statut, leurs horaires et leurs menus sont visibles sans connexion. Un compte n'est demandé que pour commander ou gérer.

## 6. Indicateurs de succès

| Objectif | Indicateur | Cible / méthode |
|---|---|---|
| Réduire l'attente | Part des commandes passées à l'avance | Mesurer après mise en service ; aucune base de comparaison n'est disponible avant le produit |
| Fiabiliser l'information | Écart entre statut affiché et réalité (horaires/disponibilité) | 0 écart attendu ; contrôler les règles de calcul et les mises à jour |
| Répondre rapidement | Temps de réponse API | < 300 ms en lecture et < 800 ms à la création d'une commande sous charge nominale |
| Protéger les données | Actions d'un gérant hors de sa portée | 0 accès non autorisé ; contrôle côté API |
| Couvrir le besoin pédagogique | User stories réalisées de bout en bout | 11 stories, chacune avec une preuve de recette |

## 7. Exigences non fonctionnelles

- **Performance :** temps de réponse visés de moins de 300 ms pour les lectures et 800 ms pour la création d'une commande sous charge nominale.
- **Sécurité :** contrôle des rôles et du périmètre par cafétéria ; mots de passe hachés avec Argon2 (ou algorithme robuste décidé par l'équipe) ; JWT de courte durée ; HTTPS en production.
- **Intégrité :** capacité de créneau correcte, prix facturé conservé, et données persistantes après redémarrage du service.
- **Maintenabilité :** code et conventions compréhensibles par une équipe qui découvre le dépôt.
- **Vérification :** chaque user story est livrée avec ses tests automatisés et une preuve de recette.

## 8. Hors périmètre du MVP

- Paiement en ligne. Le mode de paiement au retrait reste à décider avec les cafétérias avant une mise en production réelle.
- Notifications push ou e-mail en temps réel ; le statut se consulte après actualisation de la page.
- Filtrage temporel des statistiques ; les vues couvrent l'historique prévu par le MVP.
- Application native iOS ou Android ; l'interface est une application web responsive.
- Interface multilingue ; le français est la langue du MVP.

## 9. Hypothèses et dépendances

- Chaque cafétéria est rattachée à une entité ; une entité peut posséder plusieurs cafétérias.
- Les ressources matérielles sont limitées (Raspberry Pi ou VM selon le cahier Opérations) ; la solution doit rester adaptée à cette contrainte.
- Le modèle de données, les contrats API, la stack et le déploiement restent décrits dans les documents techniques sources et leurs versions actualisées.
- La réservation requiert une capacité contrôlée côté serveur. Le modèle technique doit garantir l'absence de dépassement en cas de demandes simultanées.
- Les gérants sont affectés aux cafétérias par la direction ; cette relation doit être représentée de façon explicite dans la conception technique.

## 10. Risques et décisions restantes

| Risque / décision | Conséquence | Suivi nécessaire |
|---|---|---|
| Tests automatisés incomplets | Régressions difficiles à détecter | Tests écrits avec chaque story et CI obligatoire sur `develop` et `main` depuis epic-001 ; seuil de couverture à décider ; conserver les résultats avant toute mise en production réelle |
| Paiement au retrait non défini | Adoption ou exploitation bloquée par les pratiques des cafétérias | Décision produit avec les cafétérias avant lancement réel |
| Charge et disponibilité non quantifiées | Capacité réelle inconnue aux heures de pointe | Définir un profil de charge et mesurer sur l'infrastructure cible |
| Affectation gérant/cafétéria | Risque d'accès transversal si le contrôle n'est pas appliqué à chaque route | Vérifier les permissions côté API et tester les refus d'accès |
| Réservations simultanées | Risque de dépasser la capacité d'un créneau | Garantir l'atomicité de la réservation et tester les accès concurrents |

## 11. Références

- PRD source : version 1.1 du 10 août 2026, fourni par l'équipe.
- Cahier des charges Développement (`exploration/cahier_des_charges_dev.md`) : besoins détaillés, règles métier, données, API, sécurité et performance.
- Cahier des charges Opérations (`exploration/cahier_des_charges_operations.md`) : infrastructure, conteneurs, CI/CD, sécurité et exploitation.
- Suivi des user stories : `project-docs/execution/` (`EPIC_EXECUTION.md` et un fichier par story), à conserver comme preuve d'avancement et de recette.

Les documents sources restent les références pour leurs domaines respectifs. En cas de divergence entre une règle produit de ce PRD et un ancien exemple technique, faire évoluer la conception technique pour respecter la règle produit ou consigner une décision d'équipe explicite.

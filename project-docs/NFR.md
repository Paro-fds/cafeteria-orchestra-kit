---
created: 2026-09-08T17:38:40Z
updated: 2026-12-23T18:43:35Z
---

# NFR.md — Plateforme de Cafétéria Fédérée

**Répond à :** quel niveau de qualité ce produit doit-il atteindre ?
**Dépend de :** `PRD.md` (document compagnon, et non un sous-ensemble de celui-ci).

> **Statut : première version, à valider par l'équipe.** Rédigée à partir du cahier Développement (« Dev §x ») et du cahier Opérations (« Ops §x »). Le développement n'a pas commencé : ce document fixe ce que le code devra respecter.
> **Proposition** = suggestion absente des sources, à confirmer. **À décider** = aucune source ne tranche.

---

## Performance

| Exigence | Cible | Source |
|---|---|---|
| Lecture via l'API, charge nominale | < 300 ms | Dev §6.3 |
| Création d'une commande | < 800 ms | Dev §6.3 |
| Listes volumineuses | Toujours paginées (`limit` / `offset`) | Dev §5.3, §6.2 |
| Menus et horaires | Mis en cache, invalidés dès qu'un gérant les modifie | Dev §6.2 |
| Accès aux données | Index ciblés, chargement anticipé, pas de requêtes N+1 | Dev §6.1 |

**Moment de pointe :** les heures d'affluence, autour du repas de midi (US-05).

**À décider :** la « charge nominale » (nombre d'utilisateurs simultanés) et la statistique mesurée. **Proposition :** 95e percentile, mesuré sur TEST.

**Proposition :** paginer dès le départ, mais n'ajouter le cache que si les mesures montrent que les cibles ne sont pas tenues.

## Fiabilité et disponibilité

- **« En panne » signifie :** `/health` ne répond plus depuis plus d'une minute (Ops §7.3), ou un étudiant ne peut plus consulter un menu ou commander.
- **Si PostgreSQL tombe :** rien ne fonctionne, car toutes les données en dépendent. **Proposition :** `/health` vérifie aussi la base, sinon il répondrait « ok » pendant cette panne.
- **Pendant un déploiement :** une courte coupure est à prévoir, car Docker Compose seul recrée le conteneur au lieu de remplacer les instances progressivement.
- **À décider :** objectif de disponibilité et plages de maintenance. **Proposition :** déployer hors des heures de repas.

## Capacité de montée en charge

- La montée en charge n'est pas un objectif de la V1. Le choix est un monolithe modulaire sur du matériel limité, Raspberry Pi ou VM (Dev §5.1, Ops §2.2 et §2.3).
- **Ressources à surveiller en premier (Proposition) :** le pool de connexions PostgreSQL et la mémoire du serveur, partagée avec la supervision.
- **Vrai risque à court terme :** la concurrence, pas le volume. Plusieurs étudiants peuvent réserver la dernière place d'un créneau au même instant (voir « Risques »).

## Sécurité

**Données les plus sensibles :** les comptes (noms, e-mails, mots de passe hachés), la clé de signature JWT et l'historique des commandes.

**Pire scénario :** une personne obtient le rôle `admin_direction` ou la clé JWT. Elle accède alors à toutes les cafétérias.

| Exigence | Source | Comment le vérifier |
|---|---|---|
| Mots de passe hachés (argon2 ou bcrypt) | Dev §7.1 | Test : aucun mot de passe en clair en base |
| JWT d'accès court et refresh token | Dev §7.1 | Test : un jeton expiré est refusé, la session se renouvelle |
| Contrôle du rôle et de la cafétéria gérée | Dev §7.1, §7.4 | Test de refus sur chaque route d'administration |
| Rôle jamais choisi par la personne qui s'inscrit | Découle de Dev §7.4 | Test : demander `admin_direction` à l'inscription échoue |
| Validation des entrées, requêtes paramétrées | Dev §7.2 | Schémas Pydantic, SQLAlchemy, revue |
| HTTPS partout, CORS restrictif | Dev §7.2, Ops §5 | Contrôle sur TEST |
| Limitation de débit sur les routes sensibles | Dev §7.3 | Test : réponse `429` après trop d'essais de connexion |
| Journal des actions sensibles, sans secret | Dev §7.3 | Revue des logs |
| Secrets hors du code | Dev §7.3, Ops §8.3 | Gitleaks en CI |
| Seuls les ports 22, 80 et 443 ouverts ; SSH par clé | Ops §8.1 | Scan des ports depuis l'extérieur |
| Scans des secrets, dépendances et images | Ops §8.2 | Étapes bloquantes du pipeline |

**Proposition :** ne donner aucune valeur par défaut à la clé JWT, pour que l'application refuse de démarrer sans elle, et ne jamais charger de comptes de démonstration en production.

## Utilisabilité et accessibilité

- Interface web responsive, en français (PRD §8).
- **Tâche à réussir sans aide :** trouver une cafétéria ouverte, choisir un plat et réserver un créneau.
- **Proposition :** viser WCAG 2.1 niveau AA sur ce parcours. Aucune source ne fixe de norme.
- **À décider :** comportement attendu sur une connexion mobile lente.

## Compatibilité

- Application web uniquement ; pas d'application iOS ou Android native (PRD §8).
- **Proposition :** deux dernières versions de Chrome, Firefox, Safari et Edge, avec priorité au mobile.
- Aucun système existant à connecter n'est cité. La connexion à un annuaire UEH n'est pas prévue.

## Conformité et aspects juridiques

La plateforme collecte des données personnelles : nom, e-mail, faculté et commandes. Les cahiers ne traitent pas ce sujet.

**À décider avant d'accueillir de vrais utilisateurs :**

1. les règles applicables, à vérifier auprès de l'UEH ;
2. le texte d'information affiché à l'inscription ;
3. la durée de conservation des comptes et des commandes ;
4. la personne responsable des données.

## Maintenabilité

- Monolithe découpé en cinq modules (Dev §5.2), avec les couches décrites dans `SOLUTION_DESIGN.md` §4.
- Migrations versionnées avec Alembic (Dev §5.1) et documentation OpenAPI générée (Dev §5.3).
- **Tests :** écrits avec chaque user story, et exécutés en CI dès epic-001, sur PostgreSQL.
- **Documentation :** mise à jour selon le tableau de `PROJECT_WORKFLOW.md`.
- **À décider :** seuil de couverture. **Proposition :** exiger d'abord des tests sur les accès, les créneaux et les transitions de commande, plutôt qu'un pourcentage.

## Portabilité

- L'application tourne dans des conteneurs et se configure par variables d'environnement (Dev §5.4, Ops §4.4). Elle peut changer de serveur sans réécriture.
- **Raspberry Pi :** si cette cible est retenue, les images doivent être construites pour ARM64.
- **À respecter dès le départ :** avec Vite, une adresse d'API définie par variable d'environnement est figée au moment du build. L'image construite pour TEST ne pourrait alors pas servir en PRODUCTION. **Proposition :** utiliser une adresse relative, Nginx servant le site et l'API sur le même domaine.

## Observabilité et supervision

**Composants prévus :** Prometheus, Grafana, Loki, Alertmanager (Ops §7.2).

**Alertes minimales (Ops §7.3) :**

1. espace disque faible ;
2. service arrêté depuis plus d'une minute ;
3. taux anormal d'erreurs HTTP 5xx.

**Proposition :** ajouter une alerte si la sauvegarde quotidienne échoue.

**À prévoir dans le backend :** une route de métriques, accessible seulement depuis le réseau interne.

**À décider :** seuils chiffrés, canal de notification, durée de conservation des logs et personne qui reçoit les alertes.

## Reprise après sinistre et sauvegardes

| Sujet | Exigence | Source |
|---|---|---|
| Fréquence | `pg_dump` quotidien | Ops §9.1 |
| Conservation | 14 jours (exemple) | Ops §9.1 |
| Copies | Règle 3-2-1, dont une hors site | Ops §9 |
| Restauration | Testée sur une base vierge, périodiquement | Ops §9.2 |

- **RPO :** une sauvegarde quotidienne implique de perdre jusqu'à 24 h de données. L'équipe doit confirmer que c'est acceptable.
- **RTO :** **à décider**, après avoir chronométré une première restauration.
- **Attention :** `docker compose down -v` efface la base. Cette commande, proposée dans Ops §4.5, est à réserver à un environnement jetable.

## Risques et mesures d'atténuation

| # | Risque | Gravité | Mesure |
|---|---|---|---|
| R1 | Un visiteur obtient un rôle d'administration en s'inscrivant | Critique | L'inscription crée toujours un `etudiant` ; test de refus (epic-003) |
| R2 | Deux commandes simultanées dépassent la capacité d'un créneau | Élevée | Verrouiller le créneau pendant la transaction ; test de concurrence sur PostgreSQL (epic-004) |
| R3 | Statut ouvert/fermé décalé, car un conteneur est en UTC par défaut | Élevée | Calculer dans le fuseau `America/Port-au-Prince` ; test (epic-003) |
| R4 | Une modification casse une fonction sans que personne ne le voie | Élevée | Tests avec chaque story et CI bloquante : en place depuis epic-001 (US-016, contrôles obligatoires sur `develop` et `main`) |
| R5 | Perte de la base de données | Élevée | Sauvegardes et restauration testée (epic-006) |
| R6 | L'UEH ne redirige pas les sous-domaines vers la VM à temps | Élevée | Faire la demande dès maintenant ; en attendant, tester depuis la VM ou par un tunnel SSH |
| R7 | Retour à une ancienne version impossible après une migration | Moyenne | Migrations rétrocompatibles ; sauvegarde avant déploiement (epic-007) |
| R8 | Nos conteneurs épuisent la mémoire de la VM et arrêtent les autres projets, ou l'inverse | Élevée | Limite de mémoire par conteneur ; mesure sur TEST avant d'ajouter PRODUCTION (epic-002) |

Le plus difficile à réparer serait R5 sans sauvegarde testée, puis R1 une fois le service ouvert au public.

## Dépendances

| Dépendance | Si elle est indisponible |
|---|---|
| PostgreSQL | Le service s'arrête. **Point de défaillance unique** |
| Serveur hôte (Raspberry Pi ou VM) | Le service s'arrête. **Point de défaillance unique** |
| GitHub et GitHub Actions | Plus de CI ni de déploiement automatique ; la production continue |
| Registre d'images | Pas de nouveau déploiement ; garder l'image N-1 sur le serveur |
| DNS et domaine FDS | Site inaccessible ; dépend du service informatique |
| Let's Encrypt | Sans effet immédiat ; site en erreur si le certificat expire |
| Bibliothèques Python et npm | Vulnérabilités possibles ; `pip-audit` et `npm audit` en CI |

---

*NFR.md — Plateforme de Cafétéria Fédérée.*

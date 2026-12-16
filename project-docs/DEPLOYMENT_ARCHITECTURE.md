---
created: 2026-12-15
updated: 2026-12-16T16:15:16Z
sources:
  - project-docs/exploration/cahier_des_charges_dev.md
  - project-docs/exploration/cahier_des_charges_operations.md
---

# Architecture de déploiement — Cafétéria Fédérée

## 1. Sources et décision d'architecture

Le cahier Développement définit une application web en architecture 3-tiers, monolithe modulaire : frontend React/Vite, API FastAPI, PostgreSQL via SQLAlchemy/Alembic. Le cahier Opérations cible Docker Compose, Nginx et au moins deux environnements distincts (test et production), chacun avec sa base. Cette architecture Compose est la référence de travail de ce document. Le kit d'orchestration contenait aussi un exemple Ubuntu/systemd/SSH ; ce choix n'est pas retenu ici, sauf décision ultérieure documentée.

La stack est recommandée dans le cahier Développement ; l'équipe doit confirmer qu'elle constitue le choix final avant de figer les Dockerfiles et workflows.

## 2. Schéma logique

```text
Étudiants / administrateurs
           │ HTTPS 443 (HTTP 80 redirigé)
           ▼
     Nginx + TLS
       ├── frontend React/Vite
       └── API FastAPI ─── réseau privé ─── PostgreSQL
                                  │
                          migrations Alembic

Deux piles séparées : TEST et PRODUCTION
Prometheus/Grafana/Loki/Alertmanager : cible de supervision proposée,
implantation et ressources à décider.
```

Seul Nginx est exposé publiquement sur 80/443. PostgreSQL et le port applicatif doivent rester sur des réseaux internes. Le cahier Ops suggère deux réseaux Docker pour séparer le frontal du backend et la base, et des volumes nommés pour les données.

## 3. Environnements

| Environnement | Déclenchement | Données et configuration | État |
|---|---|---|---|
| TEST / staging | Fusion sur `develop`, déploiement automatique | Base et secrets propres à TEST ; ne jamais réutiliser les données de production | Exigence source ; hôte, domaine et capacité à décider |
| Production | Promotion avec validation humaine | Base et secrets distincts ; image de version précise | Exigence source ; hôte, domaine et approbateurs à décider |

**Hôte retenu le 2026-12-16 :** la VM `fds-vm`. Son adresse, son port SSH et son compte ne s'écrivent pas dans ce dépôt public ; ils iront dans les secrets GitHub Actions. Voir les questions Q5 et Q8 de `SOLUTION_DESIGN.md` §15.

Le cahier Ops propose HTTPS sur les deux environnements et une supervision commune. Le dimensionnement de la VM, le DNS, le registre, et la stratégie de haute disponibilité ne sont pas renseignés dans les sources.

## 4. Images et déploiement

- Construire les images backend et frontend en multi-stage, comme exemples du cahier Ops.
- Utiliser des tags immuables fondés sur le SHA ou une version. **Ne pas déployer `latest`.** L'exemple Compose source qui prévoit `TAG:-latest` doit donc être corrigé dans la configuration réelle.
- Promouvoir en production l'image validée en TEST sans rebuild, si le registre et le pipeline le permettent.
- Les secrets sont injectés depuis le gestionnaire de secrets CI ou l'environnement du serveur ; `.env` réel reste hors Git. `.env.example` ne contient que des noms et valeurs fictives.
- L'exemple Dockerfile backend source utilise `curl` dans son `HEALTHCHECK` sans installer explicitement curl : vérifier l'image finale avant de reprendre cet exemple.

Le mécanisme de rollout/rollback et la conservation des anciennes images restent à concevoir. Un retour de l'image applicative précédente ne restaure pas automatiquement le schéma PostgreSQL ; les migrations doivent être rétrocompatibles ou accompagnées d'une procédure de restauration approuvée.

## 5. Sécurité et exploitation

- Nginx termine TLS ; redirection HTTP vers HTTPS et renouvellement de certificat à vérifier.
- SSH par clé, utilisateur de déploiement à privilèges minimaux, pare-feu limité aux ports requis et mises à jour système régulières.
- Backend seul accède à PostgreSQL ; aucun port DB exposé à Internet.
- JWT de courte durée avec refresh, mots de passe Argon2 ou bcrypt, contrôle RBAC et portée par cafétéria, validation des entrées, requêtes ORM paramétrées, CORS restrictif, rate limiting et journalisation sans secrets (exigences du cahier Dev).
- Endpoint `/health` pour la supervision et la validation du déploiement. Il reste à définir s'il inclut une vérification de dépendance PostgreSQL.
- Prometheus/Grafana/Loki/Alertmanager sont proposés par le cahier Ops ; déploiement, stockage, rétention et routage d'alertes restent à décider. Alertes minimales : espace disque faible, service indisponible plus d'une minute, taux HTTP 5xx anormal.

## 6. Sauvegardes et continuité

Le cahier Ops demande une sauvegarde PostgreSQL quotidienne, une conservation de 14 jours dans l'exemple, une copie sur support distinct et un test de restauration sur base vierge. Le script d'exemple doit être revu avant usage réel : le comportement précis de `docker compose down -v` supprime le volume nommé et donc les données ; cet exercice ne doit être fait que sur un environnement jetable et avec une sauvegarde vérifiée.

| Sujet | Exigence source | À compléter par l'équipe |
|---|---|---|
| Sauvegarde | `pg_dump` quotidien, copie hors machine | destination, chiffrement, droits, supervision des échecs |
| Rétention | exemple : 14 jours | politique finale et capacité disponible |
| Restauration | test périodique sur base vierge | date, durée, vérification d'intégrité et preuve |
| RPO / RTO | non chiffrés dans les cahiers | objectifs mesurables à établir |

## 7. Décisions restantes

1. Confirmer la stack recommandée et les versions exactes de Python, Node, PostgreSQL et images de base.
2. Choisir hébergement, matériel, topologie réseau, domaines, certificats et séparation physique/virtuelle des environnements.
3. Définir stratégie de déploiement Compose, rollback, migrations Alembic et compatibilité des données.
4. Choisir registre, stockage des secrets, droits SSH/sudo et procédure de rotation.
5. Fixer les objectifs de capacité, disponibilité, RPO/RTO, rétention des logs et métriques.

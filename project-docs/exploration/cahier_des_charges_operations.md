---
created: 2026-12-16T15:04:03Z
updated: 2026-12-16T15:04:03Z
---

# CAHIER DES CHARGES
## Équipe Opérations — DevOps
### Infrastructure, Déploiement et Exploitation
### Plateforme de Cafétéria Fédérée — UEH — Projet pédagogique DevOps

**Version 1.0 — 12 juillet 2026**
**Équipe Bravetech :** Guerrier Joas · Widmaken Louis · Vaillant Valcin · Paro

---

## Préambule

Ce document couvre le volet Opérations (DevOps) du projet « Plateforme de Cafétéria Fédérée », en miroir du
[cahier des charges de l'équipe Développement](cahier_des_charges_dev.md). Il répond à deux objectifs à la
fois : servir de cahier des charges exploitable pour construire, déployer et exploiter l'infrastructure, et
servir de support d'apprentissage pour maîtriser les concepts DevOps mobilisés — chaque section technique est
précédée d'un encadré **💡** qui explique le concept avant d'en détailler l'application concrète au projet.

Comme le rappelle le cours : les équipes Développement et Opérations partagent le même dépôt Git, le même
backlog et les mêmes objectifs. Il n'y a pas de « mur de la confusion » à reconstruire ici — la réussite du
projet est collective.

> 💡 **À retenir avant de commencer : qu'est-ce que le DevOps ?**
> DevOps n'est pas un outil ni un poste, mais une culture et un ensemble de pratiques qui rapprochent le
> Développement (Dev) et l'Exploitation (Ops), pour livrer plus souvent, plus vite, et avec moins de risque.
> Il repose sur cinq piliers, résumés par l'acronyme **CALMS** : **C**ulture (responsabilité partagée, sans
> blâme), **A**utomation (automatiser tout ce qui est répétitif), **L**ean (petits lots, éliminer le
> gaspillage), **M**easurement (mesurer pour s'améliorer), **S**haring (partager les connaissances et les
> outils).
> Dans ce projet, ce document EST l'application concrète de ces piliers : chaque section transforme une idée
> abstraite du cours en une décision d'infrastructure précise pour la Cafétéria Fédérée.

---

## 1. Rôle de l'équipe Opérations et périmètre du document

### 1.1 Rôle dans le projet

L'équipe Opérations ne développe pas l'application : elle lui construit une maison. Concrètement, elle est
responsable de tout ce qui permet au code produit par l'équipe Développement de tourner de façon fiable,
sécurisée et observable, du poste du développeur jusqu'à la production consultée par les étudiants.

- Installation et sécurisation des serveurs Linux (Raspberry Pi, machines virtuelles ou serveurs disponibles).
- Conteneurisation et orchestration locale (Docker, Docker Compose).
- Exposition sécurisée de l'application (reverse proxy Nginx, nom de domaine, certificat HTTPS).
- Mise en place d'au moins deux environnements distincts (test et production).
- Automatisation de l'intégration et du déploiement (CI/CD).
- Supervision, journalisation et sauvegardes.
- Sécurisation des accès et intégration de la sécurité dans le pipeline (DevSecOps).

### 1.2 Ce que ce document ne couvre pas

La conception applicative (architecture logicielle, modèle de données, API REST) est traitée dans le
[cahier des charges de l'équipe Développement](cahier_des_charges_dev.md). Ce document s'appuie sur ses
décisions — notamment le choix d'un backend monolithique modulaire (FastAPI), d'un frontend React et d'une
base PostgreSQL — sans les redéfinir.

---

## 2. Bases DevOps à maîtriser avant de construire l'infrastructure

Cette section condense, en langage simple, les notions du cours indispensables pour comprendre pourquoi
chaque choix technique des sections suivantes est fait de cette façon plutôt qu'une autre.

### 2.1 Pourquoi DevOps existe : le « mur de la confusion »

> 💡 **Le problème que DevOps résout**
> Historiquement, les développeurs voulaient livrer du changement (nouvelles fonctionnalités) et les
> opérateurs voulaient la stabilité (ne rien casser). Ces objectifs opposés créaient un « mur de la
> confusion » : le code était jeté par-dessus le mur, sans collaboration, ce qui ralentissait tout et
> multipliait les incidents.
> DevOps supprime ce mur en rendant une seule équipe responsable du cycle complet : coder, tester, déployer,
> surveiller, corriger. C'est exactement l'esprit de ce projet : Développement et Opérations avancent en
> parallèle, se synchronisent chaque semaine, et sont évalués ensemble.

### 2.2 Monolithe vs microservices : pourquoi un monolithe modulaire ici

> 💡 **Le compromis retenu pour ce projet**
> Un monolithe est une seule application déployable ; des microservices sont plusieurs petits services
> indépendants communiquant par API. Les microservices se mettent à l'échelle finement mais ajoutent une
> complexité opérationnelle importante (réseau, cohérence des données, observabilité multipliée).
> Règle d'or de l'industrie : « monolith first » — on ne découpe en microservices que lorsque la douleur
> (croissance, équipes multiples) devient réelle. La Cafétéria Fédérée reste donc un monolithe modulaire : un
> seul backend à déployer et à superviser, ce qui simplifie considérablement le travail de l'équipe
> Opérations tout en gardant un code propre côté Développement.

### 2.3 Conteneur vs machine virtuelle

> 💡 **Pourquoi Docker plutôt qu'une VM par service**
> Une VM virtualise un système d'exploitation complet (lourd, lent à démarrer). Un conteneur partage le noyau
> de l'hôte et isole seulement l'application et ses dépendances : il démarre en une seconde et consomme
> beaucoup moins de ressources — précieux sur du matériel pédagogique limité (Raspberry Pi).
> Les deux ne s'opposent pas : dans ce projet, les conteneurs Docker tournent au-dessus de machines
> virtuelles ou de Raspberry Pi qui, eux, fournissent l'isolation système et réseau de base.

### 2.4 Intégration continue, livraison continue, déploiement continu

> 💡 **Les trois notions à ne pas confondre**
> - **Intégration Continue (CI) :** chaque commit déclenche automatiquement un build et des tests, pour
>   détecter les erreurs immédiatement plutôt qu'à la fin.
> - **Livraison Continue (Continuous Delivery) :** chaque commit validé produit un artefact déployable à tout
>   moment — mais la mise en production reste une décision humaine (ex. merge manuel sur main).
> - **Déploiement Continu (Continuous Deployment) :** le déploiement se fait automatiquement, sans
>   intervention humaine, dès qu'un commit passe tous les contrôles.
>
> Dans ce projet : déploiement continu vers l'environnement de test (automatique dès qu'on fusionne sur
> develop), et livraison continue vers la production (une fusion sur main déclenche un déploiement, mais
> après validation explicite de l'équipe).

### 2.5 Infrastructure as Code (IaC) — l'infrastructure versionnée comme du code

> 💡 **Traiter les serveurs comme on traite le code**
> Plutôt que de configurer un serveur à la main (et d'oublier ensuite ce qui a été fait), l'IaC décrit
> l'infrastructure souhaitée dans des fichiers versionnés (ex. Terraform, Ansible, ou simplement des fichiers
> `docker-compose.yml` versionnés). Cela rend l'infrastructure reproductible, review-able par les pairs
> (comme du code), et restaurable après une panne.
> Pour ce projet, l'IaC minimal est déjà présent dès qu'on versionne les fichiers `docker-compose.yml`,
> `.env.example`, les configurations Nginx et les scripts de déploiement dans le dépôt Git — une IaC complète
> avec Terraform est une piste d'approfondissement (voir §Pour aller plus loin).

---

## 3. Architecture d'infrastructure cible

### 3.1 Principes retenus

1. **Deux environnements distincts au minimum :** test (validation continue) et production (utilisateurs
   réels), avec des bases de données et des configurations séparées — jamais de données de test mêlées aux
   données réelles.
2. **Un point d'entrée unique par environnement :** Nginx en reverse proxy, seul service exposé publiquement ;
   la base de données n'est jamais accessible directement depuis l'extérieur.
3. **Un nom de domaine** (ou sous-domaine institutionnel) avec certificat HTTPS valide sur les deux
   environnements.
4. **Une supervision transverse** qui observe les deux environnements depuis un même tableau de bord.

### 3.2 Schéma d'architecture

```
                         Internet (étudiants & administrateurs)
                                        │
                                        ▼
                                  DNS — cafeteria.fds.edu.ht
                                        │
                    ┌───────────────────┴───────────────────┐
                 test.*                                     www.*
                    │                                         │
                    ▼                                         ▼
      ┌─────────────────────────────┐          ┌─────────────────────────────┐
      │   ENVIRONNEMENT DE TEST     │          │  ENVIRONNEMENT DE PRODUCTION │
      │  ┌───────────────────────┐  │          │  ┌───────────────────────┐  │
      │  │ Nginx (reverse proxy  │  │          │  │ Nginx (reverse proxy  │  │
      │  │        + TLS)         │  │          │  │        + TLS)         │  │
      │  └──────────┬────────────┘  │          │  └──────────┬────────────┘  │
      │             │               │          │             │               │
      │      ┌──────┴──────┐        │          │      ┌──────┴──────┐        │
      │      ▼             ▼        │          │      ▼             ▼        │
      │  ┌────────┐   ┌──────────┐  │          │  ┌────────┐   ┌──────────┐  │
      │  │Frontend│   │ Backend  │  │          │  │Frontend│   │ Backend  │  │
      │  │(React) │   │(API REST)│  │          │  │(React) │   │(API REST)│  │
      │  └────────┘   └────┬─────┘  │          │  └────────┘   └────┬─────┘  │
      │                    ▼        │          │                    ▼        │
      │              ┌──────────┐   │          │              ┌──────────┐   │
      │              │PostgreSQL│   │          │              │PostgreSQL│   │
      │              └──────────┘   │          │              └──────────┘   │
      └──────────────────┬──────────┘          └──────────────────┬──────────┘
                          │                                        │
                          └──────────────┐        ┌────────────────┘
                                          ▼        ▼
                            SUPERVISION (transverse)
                            Prometheus + Grafana + Loki
```

### 3.3 Plan de matériel et réseau (à documenter par l'équipe)

| Élément | Décision à documenter |
| :--- | :--- |
| **Équipement** | Raspberry Pi, machine(s) virtuelle(s) (Proxmox FDS) ou serveur(s) disponible(s) — nombre et rôle de chaque machine. |
| **Plan d'adressage IP** | Adresses fixes ou réservations DHCP pour chaque serveur, par environnement. |
| **Séparation des services** | Services regroupés sur une seule machine ou répartis (reverse proxy / application / base de données / supervision) selon les ressources disponibles. |
| **Nom de domaine** | Sous-domaine institutionnel (ex. `cafeteria.fds.edu.ht`) pointant vers l'IP publique ou le tunnel utilisé. |

---

## 4. Conteneurisation avec Docker et Docker Compose

> 💡 **Ce qu'il faut comprendre avant d'écrire un Dockerfile**
> Une image Docker est un modèle figé (couches empilées) contenant le code, ses dépendances et sa
> configuration ; un conteneur est une instance en cours d'exécution de cette image. Les couches sont mises
> en cache : si une instruction du Dockerfile ne change pas, Docker réutilise le résultat déjà construit —
> d'où l'importance de l'ordre des instructions (copier les dépendances avant le code source, qui change plus
> souvent).
> Un build « multi-étapes » (multi-stage) compile l'application dans une première image complète (avec tous
> les outils de build), puis copie uniquement le résultat final dans une image minimale — l'image livrée en
> production ne contient donc pas le compilateur ni les outils de développement, ce qui la rend plus légère
> et plus sûre.
> **Règle de production :** ne jamais utiliser le tag `latest` pour déployer — toujours un tag précis (numéro
> de version ou SHA du commit), pour savoir exactement quelle version tourne et pouvoir revenir en arrière
> (rollback) si besoin.

### 4.1 Dockerfile — backend (exemple, build multi-étapes)

```dockerfile
# --- Étape 1 : build ---
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt
COPY . .

# --- Étape 2 : image finale, minimale ---
FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY --from=builder /app .
ENV PATH=/root/.local/bin:$PATH
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD curl -f http://localhost:8000/health || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 4.2 Dockerfile — frontend (exemple, build multi-étapes)

```dockerfile
# --- Étape 1 : build des assets statiques ---
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# --- Étape 2 : servir les fichiers statiques ---
FROM nginx:1.27-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
```

### 4.3 docker-compose.yml — pile complète (exemple)

```yaml
services:
  backend:
    image: ${REGISTRY}/cafeteria-backend:${TAG:-latest}
    env_file: .env
    depends_on:
      db:
        condition: service_healthy
    networks: [backend-net]

  frontend:
    image: ${REGISTRY}/cafeteria-frontend:${TAG:-latest}
    networks: [frontend-net]

  db:
    image: postgres:16-alpine
    env_file: .env
    volumes:
      - db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER}"]
      interval: 10s
      retries: 5
    networks: [backend-net]

  reverse-proxy:
    image: nginx:1.27-alpine
    ports: ["443:443", "80:80"]
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./certs:/etc/nginx/certs:ro
    depends_on: [backend, frontend]
    networks: [frontend-net, backend-net]

volumes:
  db_data:

networks:
  frontend-net:
  backend-net:
```

### 4.4 Bonnes pratiques appliquées

- Les données vivent dans un volume nommé (`db_data`) : détruire et recréer les conteneurs ne perd jamais les
  données.
- Deux réseaux Docker séparés : `frontend-net` (public) et `backend-net` (privé) — la base de données n'est
  joignable que par le backend, jamais directement par le reverse proxy ou l'extérieur.
- Configuration et secrets externalisés dans `.env` (jamais commités) — un `.env.example` documente les
  variables attendues.
- Un seul fichier `docker-compose.yml`, mais un `.env` différent par environnement (test, production) : mêmes
  images, configuration différente.

### 4.5 Livrable de validation

Démonstration attendue : détruire complètement la pile (`docker compose down -v`), la relancer (`docker
compose up -d`), et vérifier que l'application redevient fonctionnelle avec les données conservées (sauf
suppression explicite du volume) — cette procédure doit être documentée dans `docs/deploiement.md` du dépôt.

---

## 5. Exposition et sécurisation des services

> 💡 **Pourquoi un reverse proxy et pourquoi HTTPS**
> Un reverse proxy reçoit toutes les requêtes entrantes et les redistribue vers le bon service interne
> (frontend ou API), tout en cachant la topologie réelle du réseau. C'est aussi l'endroit naturel où terminer
> le chiffrement TLS : le certificat n'est installé qu'à un seul endroit, pas dans chaque service.
> HTTPS chiffre les échanges entre le navigateur et le serveur : sans lui, un mot de passe ou un token de
> session pourrait être intercepté sur le réseau. Let's Encrypt fournit des certificats gratuits,
> automatiquement renouvelables via `certbot` — il n'y a donc aucune excuse pour rester en HTTP sur un service
> public.

### 5.1 Configuration Nginx (exemple simplifié)

```nginx
server {
    listen 80;
    server_name cafeteria.fds.edu.ht;
    return 301 https://$host$request_uri;  # redirection forcée vers HTTPS
}

server {
    listen 443 ssl;
    server_name cafeteria.fds.edu.ht;

    ssl_certificate     /etc/nginx/certs/fullchain.pem;
    ssl_certificate_key /etc/nginx/certs/privkey.pem;

    location /api/ {
        proxy_pass http://backend:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        proxy_pass http://frontend:80/;
    }
}
```

### 5.2 Checklist DNS / HTTPS

- Sous-domaine configuré et pointant vers le serveur (ex. `cafeteria.fds.edu.ht` via le DNS interne FDS, ou un
  sous-domaine de test dédié).
- Certificat Let's Encrypt installé, renouvellement automatique vérifié (`cron` ou timer `systemd` pour
  `certbot renew`).
- Toute requête HTTP redirigée vers HTTPS (aucun accès en clair possible).
- Base de données et ports internes non exposés publiquement — seuls 80/443 sont ouverts sur le pare-feu du
  serveur.

---

## 6. Intégration et déploiement continus (CI/CD)

> 💡 **Ce que fait réellement un pipeline**
> Un pipeline CI/CD est une suite d'étapes automatiques déclenchées par un événement Git (push, pull request,
> merge). Chaque étape ne s'exécute que si la précédente réussit : si les tests échouent, l'image n'est
> jamais construite ; si le scan de sécurité échoue, l'image n'est jamais déployée.
> L'objectif n'est pas seulement la vitesse : c'est la confiance. Un pipeline vert signifie que le code a été
> testé, scanné et packagé exactement de la même façon à chaque fois — aucune étape manuelle oubliée.

### 6.1 Schéma du pipeline

```
Développeur           Pull Request                     CI (GitHub Actions)
git push  ────────►   vers develop  ────────►  Build ──► Tests ──► Scan sécurité ──► Image taguée
feature/*                                                                                   │
                                                                                              ▼
                                                                                        Registre d'images
                                                                                              │
                    CD                                                                       │
  Déploiement auto. ──► Health check ──► validation manuelle ──► Déploiement validé ◄─────────┘
  TEST (merge develop)  post-déploiement                          PROD (merge main)
```

### 6.2 Workflow GitHub Actions (exemple — CI)

```yaml
name: CI
on:
  pull_request:
    branches: [develop]

jobs:
  build-and-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - run: pip install -r requirements.txt
      - run: pytest --maxfail=1
      - name: Scan des dépendances
        run: pip-audit
      - name: Scan des secrets
        uses: gitleaks/gitleaks-action@v2
```

### 6.3 Workflow GitHub Actions (exemple — CD vers l'environnement de test)

```yaml
name: CD - Test
on:
  push:
    branches: [develop]

jobs:
  build-push-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build & push image
        run: |
          docker build -t $REGISTRY/cafeteria-backend:${{ github.sha }} .
          docker push $REGISTRY/cafeteria-backend:${{ github.sha }}
      - name: Déployer sur le serveur de test
        run: ssh deploy@test-server 'cd /opt/cafeteria && TAG=${{ github.sha }} docker compose pull && docker compose up -d'
      - name: Vérifier le health check
        run: curl -f https://test.cafeteria.fds.edu.ht/health
```

### 6.4 Stratégies de déploiement (à connaître, à choisir selon le contexte)

| Stratégie | Principe | Adaptée à ce projet ? |
| :--- | :--- | :--- |
| **Rolling update** | Remplacement progressif des instances, une par une, sans coupure totale. | **Oui** — stratégie par défaut recommandée, simple à mettre en place avec Docker Compose. |
| **Blue/Green** | Deux environnements identiques ; on bascule le trafic d'un coup vers le nouveau, rollback instantané si problème. | Envisageable en bonus, demande plus de ressources (deux piles en parallèle). |
| **Canary** | La nouvelle version ne reçoit qu'une petite portion du trafic au départ, avant généralisation. | Peu pertinent à cette échelle (peu d'utilisateurs simultanés) — à mentionner comme piste d'approfondissement. |

---

## 7. Supervision et observabilité

> 💡 **Les trois piliers de l'observabilité**
> - **Métriques :** des nombres mesurés dans le temps (CPU, mémoire, temps de réponse, nombre de requêtes) —
>   utiles pour détecter une tendance ou déclencher une alerte.
> - **Logs :** le récit détaillé de ce qui s'est passé, événement par événement — utiles pour comprendre
>   pourquoi un incident précis est survenu.
> - **Traces :** le parcours d'une requête à travers les différents composants — utiles pour localiser où le
>   temps est perdu dans une chaîne d'appels (moins critique ici vu l'architecture monolithique).
>
> Un **health check** est un point de terminaison simple (ex. `/health`) qui répond « tout va bien » ou
> signale un problème — il alimente à la fois Docker (redémarrage automatique d'un conteneur malade), le
> pipeline CD (on ne déploie pas si le service ne répond pas) et la supervision.

### 7.1 Schéma de la chaîne de supervision

```
SOURCES
 ├─ Backend / Frontend (métriques exposées) ───────┐
 ├─ Serveurs & conteneurs (exporters) ──────────────┼──► Prometheus (métriques) ──► Alertmanager ──► Notification
 └─ Logs applicatifs & système ──────────────────┐  │                                                (Email/Slack)
                                                  │  │
                                                  ▼  │
                                          Loki (logs)│
                                                  │  │
                                                  └──┴──► Grafana (dashboards)
```

### 7.2 Composants retenus

- **Prometheus :** interroge périodiquement (« scrape ») les métriques exposées par les conteneurs et les
  serveurs.
- **Grafana :** construit les tableaux de bord visuels à partir des données de Prometheus (et de Loki pour les
  logs).
- **Loki** (ou une pile ELK plus complète) : centralise les logs de tous les conteneurs pour une recherche
  unifiée.
- **Alertmanager :** déclenche une notification (email, Slack) quand une métrique dépasse un seuil défini.

### 7.3 Alertes minimales attendues

1. Espace disque restant sous un seuil critique.
2. Un service down (health check en échec) depuis plus d'une minute.
3. Taux d'erreur HTTP (5xx) anormalement élevé sur l'API.

---

## 8. Sécurité et DevSecOps

> 💡 **Intégrer la sécurité dans le pipeline, pas après coup**
> DevSecOps signifie que la sécurité n'est pas une étape finale confiée à quelqu'un d'autre, mais une
> responsabilité partagée, vérifiée automatiquement à chaque commit — exactement comme les tests
> fonctionnels.
> Deux familles de vérifications automatiques suffisent à couvrir l'essentiel pour ce projet : le **scan des
> secrets** (s'assurer qu'aucun mot de passe ou clé n'est commité dans le dépôt) et le **scan des
> dépendances/images** (détecter les bibliothèques ou images de base contenant des vulnérabilités connues).

### 8.1 Durcissement des serveurs (équipe Opérations)

- Connexion SSH par clé uniquement (mot de passe désactivé), port non standard si pertinent.
- Un utilisateur dédié au déploiement, sans droits root inutiles ; `sudo` restreint aux commandes nécessaires.
- Pare-feu (`ufw`/`iptables`) : seuls les ports 22 (SSH), 80 et 443 sont ouverts publiquement.
- Mises à jour système régulières et automatisées (`unattended-upgrades` ou équivalent).

### 8.2 Sécurité dans le pipeline

- `gitleaks` (ou équivalent) intégré à la CI : bloque toute pull request contenant un secret détecté.
- `Trivy` (ou équivalent) : scanne les images Docker construites à la recherche de vulnérabilités connues
  avant leur envoi au registre.
- `pip-audit` / `npm audit` : vérifie les dépendances applicatives à chaque build.

### 8.3 Gestion des secrets

- Aucun secret (mot de passe, clé JWT, identifiants base de données) n'est jamais commité — uniquement dans
  `.env`, listé dans `.gitignore`.
- En CI/CD, les secrets sont stockés dans le gestionnaire de secrets de la plateforme (GitHub Actions
  Secrets) et injectés en variables d'environnement au moment de l'exécution, jamais affichés dans les logs.

---

## 9. Sauvegardes et continuité de service

> 💡 **La règle 3-2-1**
> Une bonne politique de sauvegarde conserve **3** copies des données, sur **2** supports différents, dont
> **1** copie hors site (ailleurs que sur le serveur de production). Une sauvegarde qui n'a jamais été testée
> n'est pas une sauvegarde : elle n'est validée que le jour où on parvient réellement à restaurer les données
> à partir d'elle.

### 9.1 Mise en œuvre pour PostgreSQL

```bash
#!/usr/bin/env bash
# backup.sh — sauvegarde quotidienne, exécuté par cron
set -euo pipefail

DATE=$(date +%F)
docker exec cafeteria-db pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" | gzip > /backups/cafeteria_${DATE}.sql.gz

# Rotation : conserver 14 jours
find /backups -name '*.sql.gz' -mtime +14 -delete
```

### 9.2 Livrable attendu

- Script de sauvegarde automatisé (`cron` quotidien) versionné dans le dépôt.
- Copie régulière des sauvegardes vers un support distinct (stockage externe, autre machine).
- Test de restauration documenté : restaurer une sauvegarde sur une base vierge et vérifier l'intégrité des
  données — à refaire périodiquement, pas une seule fois.

---

## 10. Calendrier et livrables de l'équipe Opérations

| Sem. | Activités | Livrable |
| :---: | :--- | :--- |
| **1** | Note de cadrage infrastructure ; analyse des besoins techniques et contraintes | Note de cadrage |
| **2** | Conception de l'architecture d'infrastructure (réseau, serveurs, environnements, sécurité, sauvegarde, supervision) | Schéma d'architecture + plan d'infrastructure |
| **3** | Choix des équipements (Raspberry Pi / VM / serveurs) ; plan d'adressage IP | Liste du matériel + plan IP |
| **4** | Installation des systèmes Linux et configuration réseau de base | Serveurs opérationnels |
| **5** | Sécurisation initiale : SSH, utilisateurs, pare-feu, mises à jour | Serveurs sécurisés |
| **6** | Installation de Docker, Docker Compose, PostgreSQL et Nginx | Socle technique installé |
| **7** | Mise en place des environnements test et production | Environnements séparés |
| **8** | Configuration du DNS, du nom de domaine et du reverse proxy | Domaine configuré |
| **9** | Mise en place du HTTPS avec certificat SSL | Site sécurisé |
| **10** | Mise en place de GitHub Actions (CI) | Pipeline CI |
| **11** | Déploiement automatique vers l'environnement de test | Pipeline CD de test |
| **12** | Supervision, logs et alertes | Tableau de bord de supervision |
| **13** | Sauvegardes automatiques et test de restauration | Politique de sauvegarde validée |
| **14** | Déploiement de la version Release Candidate en production | Production opérationnelle |
| **15** | Tests de disponibilité, documentation et démonstration finale | Infrastructure finale documentée |

### 10.1 Points de synchronisation avec l'équipe Développement

| Sem. | Développement | Opérations |
| :---: | :--- | :--- |
| **1** | Création du dépôt Git | Préparation des serveurs |
| **3** | Base de données conçue | PostgreSQL installé |
| **6** | Première version de l'application | Docker prêt |
| **8** | API REST terminée | Reverse proxy configuré |
| **10** | Version Beta | Pipeline CI/CD opérationnel |
| **12** | Version Release Candidate | Monitoring et sauvegardes |
| **14** | Déploiement | Mise en production |
| **15** | Soutenance | Démonstration de l'infrastructure |

---

## 11. Glossaire DevOps

Vocabulaire à maîtriser pour la soutenance — chaque terme est directement utilisé dans les sections
précédentes.

| Terme | Définition |
| :--- | :--- |
| **CI (Intégration Continue)** | Automatisation du build et des tests à chaque commit. |
| **CD (Livraison / Déploiement Continu)** | Automatisation de la mise à disposition (Delivery) ou de la mise en production (Deployment) d'un artefact. |
| **Conteneur** | Instance en cours d'exécution d'une image, isolée mais partageant le noyau de l'hôte. |
| **Image Docker** | Modèle figé et versionné contenant le code, ses dépendances et sa configuration. |
| **Dockerfile** | Recette décrivant comment construire une image Docker, instruction par instruction. |
| **Docker Compose** | Outil décrivant et orchestrant plusieurs conteneurs liés (stack complète) dans un seul fichier YAML. |
| **Reverse proxy** | Service unique exposé publiquement qui redistribue le trafic vers les services internes appropriés. |
| **TLS / HTTPS** | Protocole qui chiffre les échanges entre le client et le serveur ; certificat délivré ici par Let's Encrypt. |
| **Registre d'images** | Dépôt où sont stockées et versionnées les images Docker construites par la CI. |
| **Pipeline** | Suite d'étapes automatisées (build, tests, scan, déploiement) déclenchées par un événement Git. |
| **IaC (Infrastructure as Code)** | Description de l'infrastructure dans des fichiers versionnés plutôt que par configuration manuelle. |
| **Orchestration** | Gestion automatisée du cycle de vie de nombreux conteneurs (démarrage, mise à l'échelle, auto-réparation) — typiquement Kubernetes. |
| **Health check** | Point de contrôle exposé par un service pour signaler son état de santé. |
| **Observabilité** | Capacité à comprendre l'état interne d'un système à partir de ses métriques, logs et traces. |
| **Rolling update** | Stratégie de déploiement remplaçant progressivement les anciennes instances par les nouvelles. |
| **Blue/Green** | Stratégie de déploiement basculant instantanément le trafic entre deux environnements identiques. |
| **DevSecOps** | Intégration systématique de vérifications de sécurité dans le pipeline CI/CD. |
| **Règle 3-2-1** | Politique de sauvegarde : 3 copies, 2 supports différents, 1 copie hors site. |

---

## Pour aller plus loin

- Migrer la stack vers **k3s** (Kubernetes léger) pour expérimenter répliques et auto-réparation.
- Décrire l'ensemble de l'infrastructure en **Terraform** pour une IaC complète.
- Les compétences couvertes préparent aux certifications **Linux (LPIC-1)**, **Docker**, et cloud (**AWS
  Cloud Practitioner**).

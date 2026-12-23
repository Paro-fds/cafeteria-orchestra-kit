---
created: 2026-11-23T12:00:00Z
updated: 2026-12-23T21:02:42Z
---

# ORCHESTRATION.md — Cafétéria Fédérée

**Répond à :** Qui fait quoi entre les humains, l'orchestrateur et les agents spécialisés ? Où l'humain doit-il obligatoirement décider ?
**Dépend de :** `PLAN.md` (quoi construire), `PIPELINE.md` (ce qui vérifie), `PROJECT_WORKFLOW.md` (quel document toucher).

> **Statut : en vigueur.** Reste à faire par l'équipe : attribuer les casquettes du §2 bis.
>
> **Lecture par section.** Pour lancer une story, les §4 à §5 suffisent.

---

## 1. Le schéma

```text
 ┌──────────────────────────────────────────────────────────────────────────┐
 │ HUMAINS — la squad Dev + Ops (3–4 étudiants, 4 casquettes, §2 bis)       │
 │ ✋0 choisit la US · ✋1 relit et fusionne · ✋2 approuve la production    │
 │ ✋3 applique l'infra (terraform apply, sudo sur un serveur)               │
 └────────────────────────────────┬─────────────────────────────────────────┘
                                  │ /orchestrer US-NNN
                                  ▼
 ┌──────────────────────────────────────────────────────────────────────────┐
 │ ORCHESTRATEUR — session principale + skill orchestrer                    │
 │ qualifie · écrit les briefs · vérifie les preuves · prépare la PR · journal │
 │ n'écrit PAS de code, de YAML ni d'infra lui-même                         │
 └──────┬──────────────────────────────────────────────────▲────────────────┘
        │ BRIEF écrit (§4)                  RETOUR + preuve │ escalade si blocage
        ▼                                                   │
 WORKERS — modifient le dépôt,              VERIFIERS — lisent, en parallèle,
 l'un après l'autre (ordre : §5)            après les écritures
 ┌─────┐   ┌──────────┐   ┌───────┐         ┌──────┐   ┌──────────┐
 │ dev │ → │ pipeline │ → │ infra │   ──►   │ secu │ ∥ │ reviewer │
 │ RW  │   │    RW    │   │  RW   │         │  RO  │   │    RO    │
 └─────┘   └──────────┘   └───────┘         └──────┘   └──────────┘
        │ branche feature/US-NNN
        ▼
 PR + PIPELINE CI (le juge) ──► ✋1 merge sur develop ──► STAGING (auto + smoke test)
        │                        (revue d'un pair)                 │
        │ rouge : l'orchestrateur lit le log et                    ▼
        │ renvoie un brief de correction à           ✋2 tag vX.Y.Z + « Approve and deploy »
        └─ l'agent propriétaire du fichier                         │
                                                                   ▼
                                       PRODUCTION (même artefact <rev>, rollback N-1)
```

RW = peut modifier des fichiers du dépôt · RO = lecture seule (rapporte, ne corrige pas).

## 2. Les rôles

| Rôle | Qui | Fait | Ne fait jamais |
|---|---|---|---|
| **Product Owner / Lead** | un humain | choisit la US, tranche les questions ouvertes | fusionner sa propre PR ; déléguer la décision de fusion à un agent |
| **Relecteur humain** | un autre membre de la squad | relit la PR, l'approuve et la fusionne (✋1) | approuver une PR qu'il a lui-même ouverte |
| **Orchestrateur** | session principale + skill `orchestrer` | lit l'état du projet, qualifie le risque, écrit les briefs, coordonne, vérifie les retours, prépare la PR et le journal | écrire le code applicatif, le YAML de pipeline ou l'infra ; publier une PR sans autorisation ; fusionner ou prendre une décision produit |
| **dev** | `.claude/agents/dev.md` | code applicatif + tests de la US, dans `backend/` `frontend/` | toucher `.github/`, `infra/`, un secret |
| **pipeline** | `.claude/agents/pipeline.md` | `.github/workflows/`, scripts de build/déploiement, portes de qualité | affaiblir une porte (baisser un seuil, `continue-on-error`) sans ADR |
| **infra** | `.claude/agents/infra.md` | `infra/` : Dockerfile, Compose, Nginx, Terraform, Ansible | `terraform apply`, `ssh` vers la prod, écrire un `.tfvars` réel |
| **secu** | `.claude/agents/secu.md` | scanne le diff et l'historique, liste les risques | modifier un fichier |
| **reviewer** | `.claude/agents/reviewer.md` | confronte le diff aux critères d'acceptation et à l'architecture | modifier un fichier, approuver la PR sur GitHub |

## 2 bis. Orchestration à deux niveaux : la Squad Humaine (3–4 étudiants) et l'Équipe d'Agents

En Génie Logiciel, le piège vécu a été le mode « **1 étudiant sur 1 PC qui code tout avec son agent** ». En DevOps, cette dérive détruit l'apprentissage et pénalise la note individuelle (`PRI`). On sépare donc explicitement :

1. **Niveau 1 — La Squad Humaine (propriétaire des portes et de l'architecture) :**
   Chaque équipe de 3–4 étudiants répartit les **4 casquettes DevOps** suivantes *(dans une équipe de 3, deux casquettes sont regroupées)* :
   - **Lead Pipeline & Métriques** : `PIPELINE.md`, `.github/workflows/`, seuils CI, `scripts/devops_metrics.py` et `METRICS.md`.
   - **Lead Infra & Déploiement** : cible de déploiement et son ADR, préparation serveur (ex. socle Ubuntu : `deploy`, `cafeteria`, `sudoers`, `cafeteria.service`), Nginx HTTPS, sauvegardes `pg_dump` et `DEPLOYMENT_ARCHITECTURE.md`.
   - **Lead SecOps & Observabilité** : `gitleaks`, scan SCA, pare-feu UFW/Fail2ban, rotation clés Ed25519, `/health` et `journalctl`/alertes.
   - **Lead App & Contrats** : schéma PostgreSQL partagé, contrat OpenAPI, règles métier et parité Dev/CI/Prod.

2. **Protocole multi-humains sans conflit (comment travailler en parallèle avec des agents) :**
   - **Temps 1 (en équipe, avant le code) :** figer les contrats (`PRD.md`, schéma PostgreSQL, API, `PIPELINE.md` v0) sur `develop`.
   - **Temps 2 (en parallèle) :** chaque étudiant travaille sur **sa propre branche** (`feature/US-NNN` ou worktree), pilote `/orchestrer` sur sa story ou sa tâche Ops, signe son nom dans `orchestration-log/`, et soumet une Pull Request.
   - **Règle de revue croisée :** sur GitHub, `Require approvals >= 1` interdit techniquement de fusionner sa propre PR. Tout le monde ouvre **et** relit des PR ; tout le monde touche au moins une étape du pipeline ou de l'infra.

3. **Niveau 2 — L'Équipe d'Agents :**
   Chaque humain dirige son **Orchestrateur** (`/orchestrer`), qui délègue aux 5 sous-agents spécialisés (`.claude/agents/`), sous le contrôle du pipeline CI.

## 3. Les portes humaines — non négociables

| Porte | Où | Pourquoi un humain |
|---|---|---|
| ✋ **0. Choix de la US** | avant `/orchestrer` | la priorité est une décision produit |
| ✋ **1. Merge de la PR** | GitHub, branche protégée | quelqu'un doit pouvoir expliquer ce code en soutenance |
| ✋ **2. Mise en production** | environnement GitHub `production` (required reviewers) | Continuous **Delivery** : la machine prépare, l'humain déclenche |
| ✋ **3. `terraform apply` / changement d'infra réelle** | poste d'un membre Ops | un `apply` raté détruit des données ; un agent ne doit pas avoir ce pouvoir |

Ces portes doivent être **imposées par le bon mécanisme**. `.claude/settings.json` ne s'applique qu'à Claude Code ; les protections de branches, approbations requises et checks doivent être configurés dans GitHub. Les permissions de l'outil d'agent limitent ses actions dans cet outil, mais les consignes Markdown seules ne sont pas une frontière de sécurité. Vérifier et documenter la configuration effective avant de dire qu'une porte est techniquement imposée.

## 4. Le contrat de passation (brief → retour)

Chaque délégation est un message écrit, jamais « fais la suite ». L'orchestrateur envoie un **brief** :

```markdown
BRIEF → <agent>
US : US-NNN — <titre>          Branche : feature/US-NNN-<slug>
Objectif : <une phrase>
Critères d'acceptation concernés : <copiés de US-NNN.md>
Fichiers autorisés : <chemins>
Hors périmètre : <ce qu'il ne faut pas toucher>
Preuve attendue au retour : <commande à lancer et sortie attendue>
```

L'agent rend un **retour** :

```markdown
RETOUR ← <agent>
Statut : fait | bloqué | partiel
Fichiers modifiés : <liste>
Preuve : <commande lancée + extrait de sortie>
Décisions prises en chemin : <et pourquoi>
Questions pour l'humain : <ou « aucune »>
```

Un retour sans **preuve** est refusé par l'orchestrateur et la tâche est renvoyée.

### Preuves attendues pour la Cafétéria Fédérée

Les preuves doivent couvrir les contrats des cahiers des charges :

| Domaine | Preuve à joindre au retour |
|---|---|
| API / application | tests de la fonctionnalité et vérification des critères de l'US correspondante (US-01 à US-11) |
| Données | migrations Alembic appliquées sur PostgreSQL et tests d'intégration, sur PostgreSQL 16 |
| Accès | cas étudiant/admin de cafétéria/direction, dont refus d'accès hors portée autorisée |
| Conteneurs / infra | configuration Compose valide et services attendus ; aucune valeur secrète dans les fichiers suivis |
| CI/CD | lien du run GitHub Actions, jobs exécutés et résultat ; pour un déploiement, résultat du smoke test `/health` |
| Exploitation | preuve datée de sauvegarde/restauration ou mesure d'incident si la tâche concerne ces sujets |

Commandes de preuve, à lancer depuis le dossier indiqué. Elles reprennent les étapes de la CI (`PIPELINE.md` §2) :

| Dossier | Commandes |
|---|---|
| racine | `docker compose config --quiet`, `docker compose up -d --wait db` |
| `backend/` | `uv run pytest -q`, `uv run alembic current` |
| `frontend/` | `npm run build`, `npm run lint`, `npm run lint:arch`, `npm test` |

`pip-audit`, `npm audit` et Gitleaks tournent dans la CI depuis US-016. Une preuve locale se lance avec les versions d'outils de la CI (Node 24 de `frontend/.nvmrc` et son npm, uv figé dans `ci.yml`) ; sinon le run GitHub fait foi (US-016, constat E1-15).

## 4 bis. Trois parcours selon le risque

L'orchestration doit rester proportionnée à la tâche.

| Parcours | Pour quels changements | Coordination et vérification |
|---|---|---|
| **Léger** | Documentation locale, correction de libellé, petit ajustement sans effet sur règles métier, API, schéma, authentification, dépendances, CI/CD ou infrastructure | Brief court si délégation ; un seul agent d'écriture ; vérification ciblée du diff et de la preuve ; revue complète et journal seulement si un risque apparaît |
| **Standard** | Story ou changement applicatif ordinaire : écran, route de lecture ou règle simple, sans aucun des sujets du parcours complet | Brief structuré ; un agent d'écriture, puis `reviewer` seul, sur le modèle `sonnet` ; entrée de journal courte |
| **Complet** | Règle métier sensible (commande, stock, capacité), schéma/migration, contrat d'API modifié, accès multi-cafétéria, authentification, dépendance, pipeline, déploiement, sauvegarde, sécurité ou changement transversal | Brief structuré ; séquencement selon dépendances ; vérifications `reviewer` et/ou `secu` selon le sujet ; preuve de pipeline ; entrée de journal |

Règle de décision : prendre le parcours le moins cher qui couvre le risque. Si une tâche touche à la confidentialité, au schéma ou à l'écriture de données sensibles, aux permissions, à la production ou à l'infrastructure, parcours complet. En cas d'incertitude, poser une question à l'humain ; sans réponse, parcours complet. Si un risque apparaît en route, passer au parcours complet.

## 4 ter. Budget de tokens

Chaque agent lancé repart de zéro et relit ses fichiers. Le coût dépend donc surtout du **nombre de passages** et de ce que chacun lit. Un passage est un lancement ou une reprise d'agent ; deux vérificateurs en parallèle comptent pour deux.

| Parcours | Passages prévus | Contenu |
|---|---|---|
| Léger | 0 à 1 | documentation : l'orchestrateur seul ; code : un agent d'écriture, sans vérificateur |
| Standard | 2 à 3 | 1 agent d'écriture, `reviewer`, 1 correction groupée si nécessaire |
| Complet | 3 à 5 | 1 ou 2 agents d'écriture, les vérificateurs concernés, 1 correction groupée, 1 contrôle ciblé si un bloquant a été corrigé |

**Ce qu'on ne supprime jamais pour économiser :**

- un test pour chaque critère d'acceptation ;
- la preuve, relancée par l'orchestrateur ;
- `secu` si la story touche aux accès, aux secrets, aux dépendances, à la CI ou à l'infrastructure ;
- la correction de tout bloquant, puis son contrôle.

**Modèles :** `sonnet` pour écrire et pour la relecture standard ; `opus` pour `reviewer` et `secu` en parcours complet, où une erreur coûte plus cher que la relecture.

**Mesure :** noter dans le journal les passages, les tokens et les bloquants trouvés. Les tokens se comptent dans les transcripts Claude Code (champ `usage` de chaque réponse, session principale et sous-agents), orchestrateur compris : sur US-015, il pesait 82 % des 4,8 M, et les chiffres affichés par agent n'en donnaient qu'une partie. Après trois stories, l'équipe ajuste : une relecture qui ne trouve jamais rien est réduite ; un défaut découvert après la fusion renforce le parcours concerné.

**Plafond : 6 passages par story.** Avant le septième, s'arrêter et demander à l'humain : continuer, réduire le périmètre ou reporter les constats restants. Le plafond ne permet jamais de déclarer prête une story qui a un bloquant ouvert.

1. **Une story par session.** Ouvrir une session neuve (ou `/clear`) pour chaque story : le journal et les fichiers suffisent pour reprendre.
2. **Le brief évite les recherches.** Il recopie les critères et les décisions utiles, et nomme les sections à lire, pas des documents entiers.
3. **Les vérificateurs passent une fois**, quand l'orchestrateur a vérifié la preuve et le périmètre du diff.
4. **Une seule correction groupée.** Réunir tous les constats de `secu`, de `reviewer` et de l'orchestrateur avant de renvoyer le travail.
5. **Reprendre l'agent qui a écrit le code** (`SendMessage`) pour corriger, au lieu d'en lancer un nouveau.
6. **Contrôle ciblé.** Seul le vérificateur qui a signalé un bloquant relit, et seulement `git diff <commit déjà relu>..HEAD`. L'orchestrateur contrôle lui-même le reste.
7. **Les constats non bloquants** sans effet sur les critères vont dans le fichier d'affinage. Ils ne déclenchent pas de passage.
8. **Des sorties courtes.** Résumé et échecs seulement, jamais un journal complet. Un retour tient en 30 lignes.
9. **Pas d'essaim par défaut.** Le parallèle fait gagner du temps, pas des tokens.

Ce que coûte l'orchestrateur, c'est le nombre de tours multiplié par la taille de son contexte, relu à chaque tour (US-015 : 42 tours, de 47 k à 124 k tokens). Les règles suivantes visent ces deux facteurs.

10. **Un contexte de départ léger.** Les connecteurs sans usage pour l'orchestration (documents, Drive, messagerie, agenda) restent désactivés dans les sessions de ce projet : sur US-015, l'orchestrateur partait de 47 k tokens contre 12 à 14 k pour un agent, et ces connecteurs expliquent l'essentiel de l'écart, payé à chaque tour. Le gain est à mesurer sur la story suivante.
11. **Une commande par étape de vérification.** État, diff et preuves d'un retour sont lus en une seule commande groupée, filtrée sur le résumé et les échecs ; pas de `git status`, `git diff` ou `git add` fichier par fichier. Visée : 25 tours par story au plus.
12. **L'orchestrateur ne lit pas le code pour l'agent.** Le brief nomme les fichiers et les sections à lire ; l'agent les lit. L'orchestrateur lit le diff et les preuves, pas le code existant.
13. **Les preuves déjà relancées vont aux vérificateurs.** Le brief de `secu` et de `reviewer` recopie, critère par critère, la preuve que l'orchestrateur a obtenue. Sans elle, un critère prouvé revient « non vérifié » et provoque une relance (US-015, critère 5).

## 5. Quand déléguer à qui

| La US touche… | Agents, dans l'ordre |
|---|---|
| changement applicatif local, faible risque | dev → vérification ciblée ; `reviewer` si critères/architecture concernés |
| nouvelle étape de pipeline | pipeline → `secu` (obligatoire) ; `reviewer` si critères/architecture concernés |
| nouveau service ou infra | infra → pipeline si le workflow change → `secu` si exposition/secrets/droits concernés |
| dépendance ajoutée | agent propriétaire → `secu` (obligatoire) → `reviewer` si impact fonctionnel/architecture |
| incident en staging | orchestrateur lit les logs → agent propriétaire du domaine → vérification selon cause et portée |

`∥` = en parallèle lorsque les deux audits sont justifiés : `reviewer` et `secu` sont en lecture seule.

## 5 bis. Archétypes, topologies et phases

**Les quatre archétypes** (vocabulaire universel, quel que soit l'outil) :

| Archétype | Rôle | Dans ce kit |
|---|---|---|
| Orchestrateur | planifie et répartit les sous-tâches | session principale + skill `orchestrer` |
| Worker | exécute une mission isolée et précise | `dev`, `pipeline`, `infra` |
| Monitor | surveille l'avancement et les conflits | orchestrateur (vérifie preuve/diff et run disponible) + journal si parcours complet |
| Verifier | valide la conformité avant fusion | `secu`, `reviewer`, puis le pipeline CI |

**Deux topologies :**
- **Topologie séquentielle** — utilisée quand les étapes dépendent les unes des autres. Obligatoire pour l'infrastructure et le déploiement.
- **Topologie parallèle (essaim)** — plusieurs workers `dev` en même temps, puis fusion par PR. Jamais pour `infra` ni `pipeline`. Autorisée **seulement** si les trois conditions sont réunies :
  1. les contrats (schéma SQL, contrats d'API, types partagés) sont **figés et commités** avant le lancement ;
  2. chaque worker a un **répertoire disjoint** des autres ;
  3. chaque worker travaille sur **sa propre branche, dans son propre worktree** (`git worktree add ../wt-US-NNN feature/US-NNN`), fusionnée ensuite par PR.

**Les quatre phases appliquées à la Cafétéria Fédérée :**

| Phase | Topologie | Modèle | Contenu |
|---|---|---|---|
| 01 Fondations (epic-001) | selon dépendances | — | schéma multi-facultés, contrats d'API et pipeline minimal décidés par l'équipe avant les changements dépendants |
| 02 Squelette (epic-002) | séquentielle | — | infra → pipeline → déploiement TEST → smoke test |
| 03 Essaim, optionnel (epic-003 à 005) | parallèle, sous conditions | — | workers `dev` par module, seulement si contrats figés, fichiers disjoints et branches/worktrees séparés |
| 04 Audit (avant epic-007) | lecture seule, selon le risque | — | isolation, concurrence, secrets et ports ; audit complet avant mise en production si l'équipe l'exige |

Le découpage en phases est un exemple d'organisation, pas une obligation pour chaque US. L'essaim est facultatif et vient après la stabilisation des contrats et des protections nécessaires.

**Routage de modèle :** les rôles peuvent utiliser des capacités différentes si la plateforme le permet ; les noms de modèles dans les fichiers Claude Code ne sont pas portables. Choisir selon les capacités configurées et les besoins du travail, sans en faire une exigence de processus.

**Règles d'or contre les conflits :** contrats figés avant tout parallèle · un répertoire et une branche par worker · conventions globales dans `AGENTS.md` · le modèle profond réservé aux plans et aux audits.

## 6. Règles propres à notre équipe

### Périmètre de l'orchestrateur

- Il peut lire l'état du dépôt, choisir le parcours, préparer une branche locale, vérifier le diff et les preuves, préparer le texte de PR et tenir les documents de coordination autorisés.
- Il ne modifie pas le code applicatif, les workflows ni l'infrastructure au nom des workers.
- Push, création/publication de PR, commentaire ou toute autre écriture externe exigent une autorisation explicite de l'humain. En l'absence d'autorisation, il prépare les commandes et contenus sans les exécuter.
- Il ne fusionne pas, ne tague pas, n'approuve pas la production et n'applique pas d'infrastructure réelle.

### Ordre des agents et retours

- Un agent d'écriture par périmètre à la fois lorsque les fichiers se recoupent ou qu'une dépendance existe. La séquence suit les dépendances réelles, pas un ordre fixe par rôle.
- `reviewer` examine les critères fonctionnels, l'API, les données et l'architecture ; `secu` examine les secrets, dépendances, authentification, CI et infra. Les deux peuvent examiner le même diff en parallèle après les changements.
- Le plafond de passages du §4 ter remplace l'ancien repère de trois allers-retours. Une décision métier ou d'architecture non résolue revient à l'équipe au lieu de relancer l'agent.
- Le parcours léger ne requiert pas par défaut deux audits, tous les agents ni une entrée de journal complète.

### Règles issues des premières stories

Validées le 2026-12-21.

- **Ouvrir la session dans le dossier du dépôt**, celui qui contient `.claude/`. Depuis le dossier parent, `/orchestrer` et les rôles ne sont pas chargés, et la lecture seule de `secu` et `reviewer` n'est plus imposée par leurs outils (US-013, US-014).
- **Une revue statique ne suffit pas pour un changement `infra`.** Exécuter les commandes avant de cocher les critères (US-012).
- **Toute sonde de santé est essayée dans trois cas :** base arrêtée, base figée (`docker pause`) et appels simultanés sur base saine. Le brief de `dev` les demande dès le premier passage (US-013).
- **Toute story qui ajoute des dépendances prévoit `secu` dès l'affinage** (US-014).

### Portabilité et garanties réelles

- Les fichiers `.claude/agents/`, `.claude/skills/` et `.claude/settings.json` sont écrits pour Claude Code. Un autre environnement doit adapter les rôles, outils, accès au dépôt et capacité de délégation à ses mécanismes réels.
- Si l'environnement ne sait pas lancer des sous-agents indépendants, les rôles peuvent servir de consignes de revue, mais ne constituent pas une séparation d'agents ni une garantie d'indépendance.
- La revue de pair, les protections de branches, les checks requis et l'approbation de production doivent être activés et vérifiés dans GitHub ; leur présence dans ce document ou dans un prompt ne les active pas.

### Contrats de projet à injecter dans les briefs

- Développement : stack et API issus du cahier Développement ; rôles étudiant, administrateur de cafétéria et direction ; contrôle de portée par cafétéria ; tests PostgreSQL et endpoint `/health`.
- Opérations : images Docker immuables, test puis production séparés, HTTPS, PostgreSQL non exposé, secrets hors dépôt, sauvegarde et restauration vérifiée.
- Toute ambiguïté sur réservation/capacité, isolation des entités, migration de base ou promotion/rollback est remontée à l'humain avant d'être traitée comme une règle établie.

Chaque erreur récurrente découverte est ajoutée ici ou au fichier de rôle correspondant ; les décisions métier restent documentées par l'équipe dans les documents de conception appropriés.

### Règles d'équipe issues des cahiers de charges

- Le cahier Développement constitue la référence des besoins applicatifs : rôles étudiant, administrateur de cafétéria et direction ; modules Auth, Cafétérias/Entités, Menus/Produits, Commandes et Statistiques ; API `/api/v1/…` ; PostgreSQL et endpoint `/health`.
- Le cahier Opérations constitue la référence pour la cible : Docker Compose, environnements TEST et PRODUCTION séparés, Nginx/HTTPS, PostgreSQL non exposé, CI GitHub Actions, scans de sécurité, sauvegardes et restauration testée.
- Avant de déléguer une story de commande/réservation, vérifier que l'équipe a validé la table `creneau_retrait` (`SOLUTION_DESIGN.md` §14, ADR 4) et répondu à Q2 : le cahier source ne définit pas les créneaux.
- Pour toute tâche d'autorisation, vérifier la portée par cafétéria en plus du rôle. Les données des différentes entités ne doivent pas être accessibles par un administrateur non autorisé.
- La promotion de production requiert une validation humaine. L'image de production doit être précisément versionnée ; l'exemple Compose `TAG:-latest` du cahier Ops contredit l'interdiction de `latest` énoncée dans ce même cahier.
- Une restauration de version applicative ne restaure pas le schéma PostgreSQL. Toute migration doit documenter sa compatibilité avec le rollback ou la procédure de restauration de données.
- Le kit initial cite Ubuntu/SSH/systemd comme socle, tandis que le cahier Opérations demande Docker Compose. Pour ce projet, Compose est la cible de référence proposée ; toute déviation doit être décidée et documentée par l'équipe.

Les membres nommés dans le cahier Développement sont Guerrier Joas, Widmaken Louis, Vaillant Valcin et Paro. Leur attribution des casquettes et la confirmation que cette liste représente l'équipe complète restent à faire par l'équipe ; aucun rôle nominatif n'est déduit ici.

## 7. Le journal

Chaque session d'orchestration laisse une entrée dans `project-docs/orchestration-log/` (voir son README). C'est la preuve, pour la correction, que l'orchestration a été vécue et pas reconstituée la veille du dépôt.

---
name: infra-change
description: Modifier l'infrastructure réelle de la Cafétéria Fédérée (VM Proxmox, serveurs, AWS, DNS, Docker en production) de façon sûre - description en code, plan, revue, puis application par un humain. À utiliser pour tout changement Terraform, Ansible, Compose de production, règle de pare-feu, certificat ou environnement.
created: 2026-11-23T12:00:00Z
updated: 2026-12-16T14:23:49Z
---

# Skill Changement d'infrastructure

**Principe : l'agent écrit le changement, la machine calcule ce qu'il fera, un humain l'applique.** C'est l'équivalent, pour l'infrastructure, de « l'agent écrit, le pipeline vérifie, l'humain décide ».

## 1. Décrire (agent `infra`)

- Le changement est du code dans `infra/` (Terraform, Ansible, Compose, Nginx). Jamais une commande lancée à la main sur un serveur sans trace.
- Il est rattaché à une US ou à une tâche Ops, sur une branche `feature/` ou `infra/`.

## 2. Calculer le plan (machine)

| Outil | Commande de plan | Ce qu'il faut lire en premier |
|---|---|---|
| Terraform | `terraform fmt -check && terraform validate && terraform plan -out=tfplan` | les lignes `destroy` et `replace` |
| Ansible | `ansible-playbook --check --diff` | les tâches `changed` sur la prod |
| Compose | `docker compose config` puis `docker compose up --dry-run` (si disponible) | volumes supprimés, ports publiés |

Idéalement, ce plan est un **job du pipeline** sur la PR (`terraform plan` en commentaire de PR) : le relecteur voit l'effet, pas seulement le code.

## 3. Revoir (agent `secu` + un humain Ops)

- Toute **destruction** ou **remplacement** d'une ressource qui porte des données (base, volume, bucket) exige une sauvegarde vérifiée **avant** — notez où elle est.
- Tout port ouvert vers Internet est justifié.

## 4. Appliquer (humain uniquement — ✋ porte 3)

- Un membre Ops lance `terraform apply tfplan` (ou le playbook) depuis son poste ou un job manuel protégé par un environnement GitHub à approbation.
- L'état Terraform (`terraform.tfstate`) n'est **jamais** commité : backend distant (S3 + verrou) ou, à défaut, stockage local documenté dans `DEPLOYMENT_ARCHITECTURE.md`.

## 5. Vérifier et consigner

- Smoke test de l'environnement touché.
- `DEPLOYMENT_ARCHITECTURE.md` mis à jour si le schéma a changé.
- Entrée dans `project-docs/orchestration-log/` : qui a appliqué, quand, avec quel plan.

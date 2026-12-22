---
created: 2026-11-23T12:00:00Z
updated: 2026-12-21T14:20:10Z
---

# orchestration-log/ — le journal des sessions d'orchestration

Une entrée par session `/orchestrer`, écrite par l'orchestrateur à l'étape 6, relue par l'humain. Fichiers numérotés `NNN-US-NNN.md` dans l'ordre d'écriture, numéro jamais réattribué.

**Pourquoi ce journal existe** : il est la preuve que vous avez **piloté** des agents, et pas seulement obtenu du code d'eux. Il alimente la section « travail avec les agents » du rapport et les questions individuelles de la soutenance (« racontez une fois où vous avez refusé le retour d'un agent »).

Ce n'est **pas** l'endroit des règles : une règle découverte ici part dans `ORCHESTRATION.md` §6 ou dans le fichier de l'agent, et le récit dans `reviews/`.

## Gabarit

```markdown
---
created: <UTC>
updated: <UTC>
---

# NNN — US-NNN <titre>

**Humain aux commandes :** <prénom>        **PR :** #N        **Pipeline :** vert | rouge → vert
**Agents mobilisés :** dev, secu, reviewer
**Parcours :** complet        **Passages d'agents :** 4 sur 6        **Tokens :** <si affichés>        **Bloquants trouvés :** 1

## Délégations

| # | Agent | Brief (1 ligne) | Retour | Accepté ? | Pourquoi |
|---|---|---|---|---|---|
| 1 | dev | implémenter le calcul du total | fait, 6 tests | ❌ | preuve absente — renvoyé |
| 2 | dev | idem + sortie des tests | fait | ✅ | |
| 3 | secu ∥ reviewer | audit du diff | 1 bloquant | — | requête SQL concaténée |

## Ce que l'humain a tranché
- <question posée par un agent → décision>

## Ce que le pipeline a attrapé que les agents n'avaient pas vu
- <ou « rien »>

## Règle proposée
- <règle → fichier cible> (validée : oui/non)
```

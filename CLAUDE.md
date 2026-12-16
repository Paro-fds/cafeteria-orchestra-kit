---
created: 2026-09-08T17:38:40Z
updated: 2026-12-16T14:23:49Z
---

@AGENTS.md

## Claude Code

*(Instructions propres à Claude Code uniquement — sinon ce fichier reste l'import ci-dessus et la section ci-dessous. Ne dupliquez pas le contenu d'`AGENTS.md` ici.)*

### À décider avant d'utiliser la compétence `epic` ou `user-story`

**Ces deux compétences sont écrites GitHub d'abord.** Leurs procédures de création, de mise à jour, de clôture et de suppression appellent `gh` pour créer une issue, l'ajouter à un tableau Projects, et ouvrir puis fermer des Milestones. C'est une façon légitime de suivre le travail, et ce n'est pas la seule : **c'est donc un choix que vous faites une fois et que vous consignez ici**, et non quelque chose à redécouvrir chaque fois qu'une compétence vous dit de lancer une commande qui échoue.

Répondez-y en remplissant `project-docs/PROJECT_WORKFLOW.md` § Work Tracking, puis supprimez celui des deux paragraphes ci-dessous qui ne s'applique pas :

**Si le travail est suivi sous forme de fichiers** — l'option la plus simple, et suffisante pour un projet solo ou un travail de cours :

> **Le travail est suivi sous forme de fichiers, sous `project-docs/execution/`.** Pas d'issues, pas de Milestones, pas de tableau. **Sautez toutes les étapes `gh`** des compétences `epic` et `user-story` et n'appliquez que leurs étapes d'écriture de fichiers ; ignorez leur note de réglage `[OWNER]/[REPO]`, et omettez la ligne `**GitHub Issue:**` du gabarit de chaque user story plutôt que de la remplir d'un espace réservé.

**Si le travail est suivi sur GitHub :**

> Faites le réglage unique par lequel ces deux compétences commencent : remplacez `[OWNER]/[REPO]` par ceux de ce dépôt, et `[TRACKER_PROJECT_NUMBER]` / `[Tracker Project Name]` par ceux du tableau Projects. **Faites-le avant la première user story, pas pendant** — la procédure de création de `user-story` apparie un Milestone sur une chaîne de titre exacte, donc un titre erroné échoue à mi-parcours, après que le fichier de spécification a déjà été écrit.

**Pourquoi cela appartient ici et non aux compétences.** Une compétence est une procédure ; l'outil de suivi que vous employez est une propriété de votre projet. Mettre la réponse dans le seul fichier que chaque session charge signifie que les compétences restent identiques pour tout le monde et que la décision est énoncée une seule fois, là où elle est lue.

### Une note sur la langue

Ce kit est la version française. **Sa prose est en français ; ses chemins, ses noms de fichiers et tous ses identifiants de code sont en anglais** — et ce n'est pas un oubli. Les noms de couches Feature-Sliced Design sont fixés par la méthode et le linter Steiger les reconnaît littéralement ; les préfixes du backend (`ent_`, `dal_`, `bll_`) sont vérifiés par un test ; et c'est le vocabulaire de la documentation technique que vous lirez pour le reste de votre carrière.

**Si vous écrivez en français dans ce projet, gardez cette séparation.** Un dossier `revues/` à côté d'un `reviews/` cité par cinq documents coûte plus cher que la traduction ne rapporte.

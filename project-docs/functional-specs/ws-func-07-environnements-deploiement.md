---
created: 2026-12-23T18:43:19Z
updated: 2026-12-23T18:43:35Z
---

# WS-07 — Environnements & Déploiement : comportement

> **Où commence cette spécification :** elle ne couvre que **l'environnement local de développement** livré par l'Epic 001 (US-012, US-013, US-015). TEST (epic-002) et PRODUCTION (epic-007) n'existent pas encore ; rien ici ne les décrit.

## Démarrer le projet

- Après avoir copié `.env.example` vers `.env`, **`docker compose up` démarre la base, le backend et le frontend**, sans autre étape. Le backend attend que PostgreSQL soit prêt ; le frontend attend le backend.
- **Sans `.env`**, la commande échoue et nomme la variable manquante.
- Les trois services ne sont accessibles **que depuis le poste local** (`127.0.0.1`).
- Une modification du code backend ou frontend est prise en compte sans reconstruire l'image.
- Les données de la base survivent à `docker compose down` puis `up`. `docker compose down -v` les supprime.
- Une base séparée, réservée aux tests, est créée au premier démarrage.

## État de l'API

- `GET /health` répond **`200`** quand PostgreSQL répond, **`503`** sinon (base arrêtée ou figée), en 2,5 s environ au pire, sans afficher d'adresse ni de mot de passe. Il revient à `200` dès que la base revient, sans relancer le backend.
- La page d'accueil affiche **« API disponible »** ou **« API indisponible »**. Elle ne reste jamais bloquée en chargement : au bout de 5 s sans réponse, elle affiche « API indisponible ».
- Le backend refuse de démarrer si `DATABASE_URL` manque ou est incomplète ; le message nomme la variable sans afficher sa valeur.
- La documentation OpenAPI est sur `/docs`.

## Règles non évidentes

- Sous Windows, utiliser `127.0.0.1` et non `localhost` dans `.env` : `localhost` ajoute environ 2 s par connexion et peut provoquer de faux `503`.
- Cette configuration sert au développement seulement : elle n'est pas un modèle pour les serveurs (mot de passe en clair dans `DATABASE_URL`, images non épinglées par digest).

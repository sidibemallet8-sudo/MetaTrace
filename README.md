# META TRACE

**UNDERSTAND EVERY ACTION. PROVE EVERY CAUSE.**

Base d’observabilité orientée preuves, conçue pour rapprocher les traces d’exécution du contexte du code et des changements logiciels. Il s’agit d’un MVP auto-hébergé précoce, pas d’un produit fini de production.

## Démarrer aujourd’hui

Suivre le [guide de démarrage et de rendu](docs/READY-TO-RUN.md). Avec Docker Desktop lancé, exécuter à la racine du dépôt :

```bash
docker compose up --build -d
```

Ouvrir `http://localhost:8080` ; documentation API : `http://localhost:8000/docs`.

## Fonctionnalités

- Réception OTLP HTTP/JSON, limite de taille et déduplication des spans.
- Persistance locale SQLAlchemy et endpoints de liste/détail des traces.
- Création de projets et enregistrement de dépôts Git locaux.
- Exploration en lecture seule des fichiers, symboles statiques et commits.
- Interface React de tableau de bord, traces, projets et dépôts.
- Déploiement local Docker Compose.

## Sécurité et limites

Docker Compose limite les ports à la machine locale et monte les dépôts en lecture seule. Pas d’authentification ni de contrôle par utilisateur : ne pas exposer à un réseau non fiable. Retirer les secrets et données personnelles des traces. OTLP protobuf, migrations, rétention, registre d’investigation, métadonnées de déploiement et corrélation runtime-fonction ne sont pas implémentés. Un symbole statique ne prouve pas qu’il a été exécuté ; un commit proche ne prouve pas la causalité.

Consulter [l’installation](docs/INSTALLATION.md), [l’API](docs/API.md), [la sécurité](docs/SECURITY.md) et [la feuille de route](docs/ROADMAP.md).

## Licence

Voir [LICENSE](LICENSE). Tous droits réservés ; une autorisation écrite est nécessaire.

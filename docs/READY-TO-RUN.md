# META TRACE — démarrage rapide et guide de rendu

## Lancer avec Docker Desktop

1. Installer et démarrer Docker Desktop.
2. Cloner/télécharger ce dépôt et ouvrir un terminal à sa racine.
3. Lancer `docker compose up --build -d`.
4. Ouvrir **http://localhost:8080**. Documentation API : **http://localhost:8000/docs**.
5. Arrêter avec `docker compose down`. La base reste conservée dans le volume Docker. `docker compose down -v` supprime aussi les données.

Cette configuration est prévue pour un usage local. L’application n’a pas d’authentification : ne l’exposez pas à Internet.

## Lancer sans Docker

Prérequis : Python 3.11+ et Node.js 20+.

```bash
# Terminal 1
cd backend
python -m venv .venv
# Windows PowerShell : .venv\\Scripts\\Activate.ps1
# macOS/Linux : source .venv/bin/activate
pip install -e ".[test]"
uvicorn app.main:app --reload

# Terminal 2
cd frontend
npm install
npm run dev
```

Ouvrir http://localhost:5173. Le frontend utilise l’API sur http://localhost:8000.

## Ajouter un dépôt local à analyser

Créer un dossier `repositories` à la racine du projet et y placer un dépôt Git que vous êtes autorisé à inspecter. Dans META TRACE, ouvrir **Repositories** et ajouter son chemin relatif (par exemple `mon-api`). L’inspection est en lecture seule et n’exécute pas le code source.

## Envoyer une trace de démonstration

```bash
curl -X POST http://localhost:8000/api/v1/otlp/v1/traces \
  -H 'Content-Type: application/json' \
  -d '{"resourceSpans":[{"resource":{"attributes":[{"key":"service.name","value":{"stringValue":"demo"}}]},"scopeSpans":[{"spans":[{"traceId":"0123456789abcdef0123456789abcdef","spanId":"0123456789abcdef","name":"demo operation","startTimeUnixNano":"1760000000000000000","endTimeUnixNano":"1760000000100000000","status":{"code":1}}]}]}]}'
```

Actualiser le tableau de bord pour afficher la trace. L’ingestion accepte le JSON uniquement ; le protocole protobuf n’est pas implémenté.

## Vérifications avant le rendu

```bash
cd backend
pip install -e ".[test]"
pytest -q
cd ../frontend
npm install
npm run build
```

GitHub Actions lance les mêmes vérifications après les pushes et les pull requests. Consultez l’onglet Actions pour le résultat réel : la présence d’un workflow ne garantit pas qu’il a réussi.

## Limites à présenter honnêtement

META TRACE est un MVP utilisable localement, pas une plateforme d’analyse causale prête pour la production. Il n’y a pas d’authentification, de contrôle multi-utilisateur, de migrations de schéma, de rétention automatique, d’ingestion protobuf ni de registre d’investigation complet. Les traces et éléments statiques du code sont affichés, mais l’application ne prouve pas quelle fonction a été exécutée ni quel commit a causé un événement. Retirer les données personnelles et secrets des traces. Vérifier la licence du dépôt : une autorisation écrite est requise.

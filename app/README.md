# Playlist API

Petite API FastAPI + PostgreSQL, application de démonstration du lab Kubernetes.
Pour l'instant : CRUD sur les **artistes** et les **morceaux**.

## Lancer en local

```bash
cd app
cp .env.example .env          # identifiants locaux, jamais versionnés
docker compose up --build
```

- API : http://localhost:8000
- Documentation interactive (Swagger) : http://localhost:8000/docs

Tout effacer, base comprise : `docker compose down -v`.

## Données de démonstration

```bash
docker compose run --rm seed
```

Charge `playlist_api/seed_data/catalog.json` (20 artistes, ~160 morceaux).
C'est une tâche ponctuelle, séparée de l'API (dans Kubernetes : un Job). Elle :
- valide tout le catalogue avec les modèles de l'API **avant** d'écrire quoi que ce soit ;
- crée le schéma si besoin (pas besoin que l'API ait démarré) ;
- est **idempotente** : si des artistes existent déjà, elle ne fait rien ;
- écrit tout dans une seule transaction (tout ou rien).

Pour recharger depuis zéro : `docker compose down -v && docker compose up -d && docker compose run --rm seed`.

Les titres sont recoupés avec des discographies publiques ; les durées sont
approximatives et la popularité est inventée.

## Variables d'environnement

| Variable       | Obligatoire | Défaut | Rôle |
|----------------|-------------|--------|------|
| `DATABASE_URL` | oui         | aucun  | `postgresql://user:motdepasse@hôte:5432/base` |
| `PORT`         | non         | `8000` | port d'écoute HTTP |
| `LOG_LEVEL`    | non         | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |

Une valeur absente ou invalide arrête l'application au démarrage (code de sortie 2), avec un message explicite.

## Endpoints

| Méthode | Chemin            | Description |
|---------|-------------------|-------------|
| GET     | `/healthz`        | Liveness : le processus répond (ne teste pas la base) |
| GET     | `/readyz`         | Readiness : l'API **et** la base répondent, sinon 503 |
| POST    | `/artists`        | Créer un artiste |
| GET     | `/artists`        | Lister (`?genre=`, `?kind=solo\|group`, `?limit=`, `?offset=`) |
| GET     | `/artists/{id}`   | Lire |
| PATCH   | `/artists/{id}`   | Modifier partiellement |
| DELETE  | `/artists/{id}`   | Supprimer (409 s'il a encore des morceaux) |
| POST    | `/tracks`         | Créer un morceau |
| GET     | `/tracks`         | Lister (`?artist_id=`, `?genre=`, `?limit=`, `?offset=`) |
| GET     | `/tracks/{id}`    | Lire |
| PATCH   | `/tracks/{id}`    | Modifier partiellement |
| DELETE  | `/tracks/{id}`    | Supprimer |

Exemple :

```bash
curl -X POST localhost:8000/artists -H 'content-type: application/json' \
  -d '{"name":"Daft Punk","kind":"group","genres":["electro","house"],"country":"FR","formed_year":1993}'

curl -X POST localhost:8000/tracks -H 'content-type: application/json' \
  -d '{"title":"One More Time","artist_id":1,"genres":["house"],"duration_ms":320000,"popularity":85}'
```

## Comportement dans un conteneur

- **Logs** sur stdout (`docker compose logs api`, plus tard `kubectl logs`).
- **Sans état** : tout est en base, on peut lancer N réplicas.
- **Schéma** créé au démarrage (`playlist_api/schema.sql`, idempotent). Un verrou
  Postgres évite que plusieurs réplicas qui démarrent en même temps se marchent dessus.
- **SIGTERM** : plus de nouvelles connexions, les requêtes en cours ont 20 s
  pour se terminer, puis le pool de connexions est fermé.
- Utilisateur **non root** (UID 10001).

## Dépendances

`requirements.in` liste les dépendances directes ; `requirements.txt` les fige
toutes, dépendances transitives comprises. Pour mettre à jour :

```bash
uv pip compile requirements.in --python-version 3.12 -o requirements.txt
```

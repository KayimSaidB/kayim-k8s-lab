"""Remplit la base avec le catalogue de démonstration.

    python -m playlist_api.seed

Pensé pour tourner comme une tâche ponctuelle, à côté de l'API et pas dedans :
`docker compose run --rm seed` en local, un Job dans Kubernetes.

Propriétés :
- **Validation d'abord** : tout le catalogue passe par les mêmes modèles
  Pydantic que l'API avant le premier INSERT. Une donnée invalide = on
  s'arrête sans avoir rien écrit.
- **Autonome** : applique le schéma lui-même, il ne dépend pas de l'API
  (le Job peut démarrer avant les Pods de l'API).
- **Idempotent** : si la table artists contient déjà des lignes, il ne fait
  rien. On peut relancer le Job autant de fois qu'on veut.
- **Tout ou rien** : une seule transaction. Si quoi que ce soit échoue au
  milieu, la base revient à son état d'avant (ROLLBACK).
- **Code de sortie** : 0 = succès ou déjà fait ; autre = échec. C'est ce que
  regarde Kubernetes pour décider de relancer le Job.
"""

import json
import logging
import sys
from importlib.resources import files
from typing import Any

import psycopg
from psycopg.rows import dict_row
from pydantic import ValidationError

from playlist_api import crud, db
from playlist_api.config import ConfigError, load_settings
from playlist_api.logging_setup import configure_logging
from playlist_api.models import ArtistCreate, TrackCreate

log = logging.getLogger("playlist_api.seed")

# Verrou distinct de celui du schéma : deux seeds lancés en parallèle (Job
# relancé pendant qu'un premier tourne encore) passent l'un après l'autre,
# et le second voit que le travail est fait.
_SEED_LOCK_ID = 7_365_002

# Champs d'une sortie (album, EP...) hérités par chacun de ses morceaux.
_INHERITED = ("release_date", "producer", "explicit", "genres")

Catalog = list[tuple[ArtistCreate, list[TrackCreate]]]


def parse_duration(text: str) -> int:
    """'5:55' -> 355000 (millisecondes)."""
    minutes, seconds = text.split(":")
    return (int(minutes) * 60 + int(seconds)) * 1000


def load_catalog() -> Catalog:
    raw = json.loads(files("playlist_api").joinpath("seed_data/catalog.json").read_text(encoding="utf-8"))
    catalog: Catalog = []
    for entry in raw["artists"]:
        releases = entry.pop("releases")
        artist = ArtistCreate.model_validate(entry)
        tracks = []
        for release in releases:
            for item in release["tracks"]:
                fields: dict[str, Any] = {k: release[k] for k in _INHERITED if k in release}
                fields.setdefault("genres", artist.genres)
                fields |= {k: v for k, v in item.items() if k != "duration"}
                fields["duration_ms"] = parse_duration(item["duration"])
                # artist_id n'est connu qu'après l'INSERT de l'artiste : on
                # valide avec une valeur provisoire, remplacée au moment
                # d'écrire.
                fields["artist_id"] = 0
                tracks.append(TrackCreate.model_validate(fields))
        catalog.append((artist, tracks))
    return catalog


def seed(conn: psycopg.Connection, catalog: Catalog) -> bool:
    """Insère le catalogue. Renvoie False s'il n'y avait rien à faire."""
    with conn.transaction():
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (_SEED_LOCK_ID,))
        if conn.execute("SELECT EXISTS (SELECT 1 FROM artists) AS seeded").fetchone()["seeded"]:  # type: ignore[index]
            return False
        for artist, tracks in catalog:
            artist_id = crud.insert(conn, "artists", artist.model_dump())["id"]
            for track in tracks:
                crud.insert(conn, "tracks", track.model_dump() | {"artist_id": artist_id})
    return True


def main() -> None:
    try:
        settings = load_settings()
    except ConfigError as exc:
        configure_logging("INFO")
        log.critical("configuration invalide : %s", exc)
        sys.exit(2)
    configure_logging(settings.log_level)

    try:
        catalog = load_catalog()
    except (ValidationError, KeyError, ValueError) as exc:
        log.critical("catalogue invalide, rien n'a été écrit :\n%s", exc)
        sys.exit(1)
    n_tracks = sum(len(tracks) for _, tracks in catalog)
    log.info("catalogue valide : %d artistes, %d morceaux", len(catalog), n_tracks)

    # Une simple connexion suffit (pas de pool) : une tâche, un client.
    # autocommit=True : les transactions sont ouvertes explicitement par
    # conn.transaction(), rien n'est laissé implicite.
    with psycopg.connect(settings.database_url, row_factory=dict_row, autocommit=True, connect_timeout=10) as conn:
        db.apply_schema(conn)
        if seed(conn, catalog):
            log.info("seed terminé : %d artistes, %d morceaux insérés", len(catalog), n_tracks)
        else:
            log.info("la base contient déjà des artistes : seed ignoré")


if __name__ == "__main__":
    main()

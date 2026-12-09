"""Accès à PostgreSQL : pool de connexions et création du schéma."""

import logging
from importlib.resources import files

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

log = logging.getLogger(__name__)

# Identifiant arbitraire (mais fixe) du verrou consultatif qui sérialise la
# création du schéma entre plusieurs réplicas démarrant en même temps.
_SCHEMA_LOCK_ID = 7_365_001

# Taille du pool PAR POD. Dans Kubernetes, le total est
# réplicas × max_size : il doit rester sous max_connections de Postgres (100
# par défaut). Avec 5 et 3 réplicas, on est à 15, large marge.
_POOL_MIN_SIZE = 1
_POOL_MAX_SIZE = 5


def create_pool(database_url: str) -> ConnectionPool:
    return ConnectionPool(
        conninfo=database_url,
        min_size=_POOL_MIN_SIZE,
        max_size=_POOL_MAX_SIZE,
        # Les lignes reviennent sous forme de dict -> directement sérialisables
        # par Pydantic.
        # connect_timeout : une base injoignable fait échouer vite au lieu
        # de bloquer un thread (et donc /readyz) indéfiniment.
        kwargs={"row_factory": dict_row, "connect_timeout": 5},
        # Vérifie une connexion avant de la prêter : si Postgres a redémarré,
        # les connexions mortes sont jetées au lieu de faire échouer une requête.
        check=ConnectionPool.check_connection,
        open=False,
        name="playlist-api",
    )


def open_pool(pool: ConnectionPool, timeout: float) -> None:
    """Ouvre le pool et attend une première connexion.

    psycopg_pool réessaie en boucle en arrière-plan : si Postgres n'est pas
    encore prêt, on attend jusqu'à `timeout` secondes puis on échoue. Échouer
    au démarrage est le bon comportement dans Kubernetes : le Pod redémarre
    (avec un délai croissant) au lieu de tourner dans un état bancal.
    """
    pool.open(wait=True, timeout=timeout)


def init_schema(pool: ConnectionPool) -> None:
    with pool.connection() as conn:
        apply_schema(conn)


def apply_schema(conn: Connection) -> None:
    """Crée les tables manquantes. Utilisé par l'API et par le seed."""
    sql = files("playlist_api").joinpath("schema.sql").read_text(encoding="utf-8")
    with conn.transaction():
        # Pourquoi un verrou ? Avec un Deployment à 3 réplicas, 3 Pods
        # exécutent ce code en même temps. Deux "CREATE TABLE IF NOT EXISTS"
        # concurrents peuvent quand même entrer en conflit dans Postgres
        # (erreur de doublon sur le catalogue). pg_advisory_xact_lock fait
        # passer les Pods un par un ; le verrou est relâché en fin de
        # transaction.
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (_SCHEMA_LOCK_ID,))
        conn.execute(sql)  # type: ignore[arg-type]  # plusieurs instructions, sans paramètre
    log.info("schéma de base de données vérifié")


def ping(pool: ConnectionPool, timeout: float) -> None:
    """Lève une exception si la base ne répond pas dans le délai."""
    with pool.connection(timeout=timeout) as conn:
        conn.execute("SELECT 1")

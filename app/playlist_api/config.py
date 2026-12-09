"""Configuration lue uniquement depuis les variables d'environnement.

Principe "12-factor" : le même artefact (l'image Docker) tourne partout,
seul l'environnement change (docker-compose en local, ConfigMap/Secret dans
Kubernetes). Aucune valeur sensible n'a de valeur par défaut : si
DATABASE_URL manque, l'application refuse de démarrer avec un message clair
plutôt que de se connecter silencieusement à une base inattendue.
"""

import os
from dataclasses import dataclass

_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    database_url: str
    port: int
    log_level: str


def load_settings() -> Settings:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise ConfigError("DATABASE_URL est obligatoire (ex. postgresql://user:pass@host:5432/db)")

    raw_port = os.environ.get("PORT", "8000")
    try:
        port = int(raw_port)
    except ValueError:
        raise ConfigError(f"PORT doit être un entier, reçu {raw_port!r}") from None
    if not 1 <= port <= 65535:
        raise ConfigError(f"PORT hors limites : {port}")

    log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
    if log_level not in _LOG_LEVELS:
        raise ConfigError(f"LOG_LEVEL doit valoir l'un de {sorted(_LOG_LEVELS)}, reçu {log_level!r}")

    return Settings(database_url=database_url, port=port, log_level=log_level)

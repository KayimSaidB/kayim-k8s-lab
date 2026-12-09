"""Point d'entrée : `python -m playlist_api`.

On lance uvicorn depuis Python plutôt qu'avec la commande `uvicorn ...` pour
deux raisons :
1. le port vient de la variable PORT, lue et validée par notre config
   (pas besoin d'un shell dans le Dockerfile pour faire `--port $PORT`) ;
2. le processus Python est directement le PID 1 du conteneur et reçoit donc
   lui-même le SIGTERM envoyé par Docker / Kubernetes.

Arrêt propre sur SIGTERM (ce que fait Kubernetes quand il supprime un Pod) :
uvicorn arrête d'accepter de nouvelles connexions, laisse finir les requêtes
en cours (au plus GRACEFUL_SHUTDOWN_S secondes), puis exécute la fin du
lifespan (fermeture du pool). Ce délai doit rester inférieur au
terminationGracePeriodSeconds du Pod (30 s par défaut), sinon Kubernetes
envoie SIGKILL avant la fin.
"""

import logging
import sys

import uvicorn

from playlist_api.config import ConfigError, load_settings
from playlist_api.logging_setup import configure_logging
from playlist_api.main import create_app

GRACEFUL_SHUTDOWN_S = 20


def main() -> None:
    try:
        settings = load_settings()
    except ConfigError as exc:
        configure_logging("INFO")
        logging.getLogger("playlist_api").critical("configuration invalide : %s", exc)
        sys.exit(2)

    configure_logging(settings.log_level)
    uvicorn.run(
        create_app(settings),
        host="0.0.0.0",  # dans un conteneur, écouter sur toutes les interfaces
        port=settings.port,
        log_config=None,  # garder notre configuration de logs (voir logging_setup)
        timeout_graceful_shutdown=GRACEFUL_SHUTDOWN_S,
    )


if __name__ == "__main__":
    main()

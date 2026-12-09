"""Logs sur la sortie standard.

Dans un conteneur, l'application ne gère ni fichiers ni rotation : elle écrit
sur stdout, le runtime (Docker, kubelet) collecte, et `kubectl logs` /
un collecteur (Loki, Fluent Bit...) s'occupe du reste.

Les loggers d'uvicorn ("uvicorn", "uvicorn.error", "uvicorn.access") sont
lancés sans configuration propre (log_config=None dans __main__) : ils
remontent donc vers ce handler racine et partagent le même format.
"""

import logging
import sys


def configure_logging(level: str) -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    )
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)

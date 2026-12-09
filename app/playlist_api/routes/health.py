"""Sondes de santé, pensées pour les probes Kubernetes.

- /healthz -> livenessProbe. Répond "le processus est vivant et sert des
  requêtes HTTP". Ne teste PAS la base, volontairement : si Postgres tombe,
  on ne veut pas que Kubernetes redémarre tous les Pods de l'API en boucle
  (ça ne réparerait rien et ajouterait du chaos).

- /readyz -> readinessProbe. Répond "je peux traiter du trafic", donc teste
  la base. En cas d'échec (503), Kubernetes retire le Pod des endpoints du
  Service sans le tuer ; il y revient dès que la base répond.
"""

import logging

from fastapi import APIRouter, Request, Response, status

from playlist_api import db

router = APIRouter(tags=["santé"])
log = logging.getLogger(__name__)

_READY_TIMEOUT_S = 2.0


@router.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
def readyz(request: Request, response: Response) -> dict[str, str]:
    try:
        db.ping(request.app.state.pool, timeout=_READY_TIMEOUT_S)
    except Exception as exc:  # toute erreur = pas prêt ; le détail va dans les logs
        log.warning("readyz : base de données indisponible : %s", exc)
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unavailable", "database": "down"}
    return {"status": "ok", "database": "up"}

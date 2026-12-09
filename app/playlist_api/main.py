"""Assemblage de l'application FastAPI et cycle de vie."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from psycopg import errors

from playlist_api import db
from playlist_api.config import Settings
from playlist_api.routes import artists, health, tracks

log = logging.getLogger(__name__)

# Délai max pour joindre Postgres au démarrage avant d'abandonner.
_STARTUP_DB_TIMEOUT_S = 30.0


def create_app(settings: Settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        # --- Démarrage : exécuté avant d'accepter la moindre requête --------
        pool = db.create_pool(settings.database_url)
        log.info("connexion à la base de données...")
        db.open_pool(pool, timeout=_STARTUP_DB_TIMEOUT_S)
        db.init_schema(pool)
        app.state.pool = pool
        log.info("application prête")
        try:
            yield
        finally:
            # --- Arrêt : exécuté après SIGTERM, une fois les requêtes en
            # cours terminées (voir __main__.py) ----------------------------
            log.info("fermeture du pool de connexions")
            pool.close()

    app = FastAPI(title="Playlist API", version="0.1.0", lifespan=lifespan)
    app.include_router(health.router)
    app.include_router(artists.router)
    app.include_router(tracks.router)

    # Une contrainte de la base violée (NOT NULL, CHECK) signifie que le
    # client a envoyé une donnée invalide qui a échappé à Pydantic, par ex.
    # PATCH {"name": null}. C'est une erreur du client (422), pas un 500.
    @app.exception_handler(errors.NotNullViolation)
    @app.exception_handler(errors.CheckViolation)
    async def _constraint_violation(_: Request, exc: errors.IntegrityError) -> JSONResponse:
        detail = exc.diag.message_primary or "contrainte de données violée"
        return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, content={"detail": detail})

    return app

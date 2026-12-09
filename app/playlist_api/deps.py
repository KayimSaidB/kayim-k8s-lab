"""Dépendances FastAPI partagées par les routes."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from psycopg import Connection


def get_conn(request: Request) -> Iterator[Connection]:
    """Prête une connexion du pool le temps d'une requête.

    Le `with` ouvre une transaction : COMMIT si la route se termine
    normalement, ROLLBACK si elle lève une exception. La connexion retourne
    ensuite au pool. Rien n'est gardé en mémoire entre deux requêtes :
    l'application est sans état, tout est en base.
    """
    with request.app.state.pool.connection() as conn:
        yield conn


Conn = Annotated[Connection, Depends(get_conn)]

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from psycopg import errors

from playlist_api import crud
from playlist_api.deps import Conn
from playlist_api.models import Artist, ArtistCreate, ArtistUpdate

router = APIRouter(prefix="/artists", tags=["artistes"])
TABLE = "artists"


def _not_found(artist_id: int) -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, f"artiste {artist_id} introuvable")


@router.post("", status_code=status.HTTP_201_CREATED)
def create_artist(body: ArtistCreate, conn: Conn) -> Artist:
    return Artist(**crud.insert(conn, TABLE, body.model_dump()))


@router.get("")
def list_artists(
    conn: Conn,
    genre: str | None = None,
    kind: Annotated[str | None, Query(pattern="^(solo|group)$")] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Artist]:
    rows = crud.list_rows(conn, TABLE, filters={"kind": kind}, genre=genre, limit=limit, offset=offset)
    return [Artist(**row) for row in rows]


@router.get("/{artist_id}")
def get_artist(artist_id: int, conn: Conn) -> Artist:
    row = crud.get(conn, TABLE, artist_id)
    if row is None:
        raise _not_found(artist_id)
    return Artist(**row)


@router.patch("/{artist_id}")
def update_artist(artist_id: int, body: ArtistUpdate, conn: Conn) -> Artist:
    # exclude_unset : seuls les champs réellement envoyés sont modifiés.
    row = crud.update(conn, TABLE, artist_id, body.model_dump(exclude_unset=True))
    if row is None:
        raise _not_found(artist_id)
    return Artist(**row)


@router.delete("/{artist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_artist(artist_id: int, conn: Conn) -> None:
    try:
        deleted = crud.delete(conn, TABLE, artist_id)
    # Avec ON DELETE RESTRICT, Postgres lève RestrictViolation (23001) ;
    # avec le défaut NO ACTION, ce serait ForeignKeyViolation (23503).
    except (errors.RestrictViolation, errors.ForeignKeyViolation):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"l'artiste {artist_id} a encore des morceaux ; supprimez-les d'abord",
        ) from None
    if not deleted:
        raise _not_found(artist_id)

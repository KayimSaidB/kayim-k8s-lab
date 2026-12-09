from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from psycopg import errors

from playlist_api import crud
from playlist_api.deps import Conn
from playlist_api.models import Track, TrackCreate, TrackUpdate

router = APIRouter(prefix="/tracks", tags=["morceaux"])
TABLE = "tracks"


def _not_found(track_id: int) -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, f"morceau {track_id} introuvable")


def _unknown_artist() -> HTTPException:
    return HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "artist_id ne correspond à aucun artiste")


@router.post("", status_code=status.HTTP_201_CREATED)
def create_track(body: TrackCreate, conn: Conn) -> Track:
    try:
        return Track(**crud.insert(conn, TABLE, body.model_dump()))
    except errors.ForeignKeyViolation:
        raise _unknown_artist() from None


@router.get("")
def list_tracks(
    conn: Conn,
    artist_id: int | None = None,
    genre: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Track]:
    rows = crud.list_rows(conn, TABLE, filters={"artist_id": artist_id}, genre=genre, limit=limit, offset=offset)
    return [Track(**row) for row in rows]


@router.get("/{track_id}")
def get_track(track_id: int, conn: Conn) -> Track:
    row = crud.get(conn, TABLE, track_id)
    if row is None:
        raise _not_found(track_id)
    return Track(**row)


@router.patch("/{track_id}")
def update_track(track_id: int, body: TrackUpdate, conn: Conn) -> Track:
    try:
        row = crud.update(conn, TABLE, track_id, body.model_dump(exclude_unset=True))
    except errors.ForeignKeyViolation:
        raise _unknown_artist() from None
    if row is None:
        raise _not_found(track_id)
    return Track(**row)


@router.delete("/{track_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_track(track_id: int, conn: Conn) -> None:
    if not crud.delete(conn, TABLE, track_id):
        raise _not_found(track_id)

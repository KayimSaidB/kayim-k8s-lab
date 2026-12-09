"""Schémas Pydantic : ce que l'API accepte et renvoie.

Trois variantes par ressource :
- XxxCreate : le corps d'un POST (champs obligatoires + valeurs par défaut) ;
- XxxUpdate : le corps d'un PATCH (tout est optionnel, on ne modifie que ce
  qui est envoyé) ;
- Xxx       : la réponse (avec id et horodatages générés par la base).

La validation ici double volontairement les contraintes CHECK de la base :
Pydantic renvoie une erreur 422 lisible, la base reste le dernier rempart.
"""

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

ArtistKind = Literal["solo", "group"]
Genre = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=50)]
CountryCode = Annotated[str, StringConstraints(to_upper=True, pattern=r"^[A-Za-z]{2}$")]


class _Input(BaseModel):
    # Refuse les champs inconnus : une faute de frappe ("gender" au lieu de
    # "genres") donne une erreur au lieu d'être ignorée en silence.
    model_config = ConfigDict(extra="forbid")


# --- Artistes ---------------------------------------------------------------


class ArtistCreate(_Input):
    name: str = Field(min_length=1, max_length=200)
    kind: ArtistKind = "solo"
    genres: list[Genre] = []
    country: CountryCode | None = None
    formed_year: int | None = Field(default=None, ge=1900, le=2100)


class ArtistUpdate(_Input):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    kind: ArtistKind | None = None
    genres: list[Genre] | None = None
    country: CountryCode | None = None
    formed_year: int | None = Field(default=None, ge=1900, le=2100)


class Artist(ArtistCreate):
    model_config = ConfigDict(extra="ignore")
    id: int
    created_at: datetime
    updated_at: datetime


# --- Morceaux ---------------------------------------------------------------


class TrackCreate(_Input):
    title: str = Field(min_length=1, max_length=300)
    artist_id: int
    genres: list[Genre] = []
    duration_ms: int = Field(gt=0, description="Durée en millisecondes")
    popularity: int = Field(default=0, ge=0, le=100)
    producer: str | None = Field(default=None, max_length=200)
    release_date: date | None = None
    explicit: bool = False


class TrackUpdate(_Input):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    artist_id: int | None = None
    genres: list[Genre] | None = None
    duration_ms: int | None = Field(default=None, gt=0)
    popularity: int | None = Field(default=None, ge=0, le=100)
    producer: str | None = Field(default=None, max_length=200)
    release_date: date | None = None
    explicit: bool | None = None


class Track(TrackCreate):
    model_config = ConfigDict(extra="ignore")
    id: int
    created_at: datetime
    updated_at: datetime

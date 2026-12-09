"""Requêtes SQL génériques pour une table "simple" (id + colonnes + horodatages).

On écrit le SQL à la main avec psycopg plutôt que d'utiliser un ORM : pour un
lab, voir exactement ce qui part vers Postgres vaut plus que l'abstraction.

Sécurité : les VALEURS passent toujours en paramètres (%s), jamais par
concaténation. Les NOMS de colonnes, eux, viennent des modèles Pydantic
(liste fermée) et sont échappés par sql.Identifier : pas d'injection SQL
possible même si on construit la requête dynamiquement.
"""

from typing import Any

from psycopg import Connection, sql


def insert(conn: Connection, table: str, values: dict[str, Any]) -> dict[str, Any]:
    query = sql.SQL("INSERT INTO {table} ({cols}) VALUES ({vals}) RETURNING *").format(
        table=sql.Identifier(table),
        cols=sql.SQL(", ").join(map(sql.Identifier, values)),
        vals=sql.SQL(", ").join(sql.Placeholder() * len(values)),
    )
    return conn.execute(query, list(values.values())).fetchone()  # type: ignore[return-value]


def get(conn: Connection, table: str, row_id: int) -> dict[str, Any] | None:
    query = sql.SQL("SELECT * FROM {table} WHERE id = %s").format(table=sql.Identifier(table))
    return conn.execute(query, (row_id,)).fetchone()  # type: ignore[return-value]


def list_rows(
    conn: Connection,
    table: str,
    *,
    filters: dict[str, Any],
    genre: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    conditions: list[sql.Composable] = []
    params: list[Any] = []
    for column, value in filters.items():
        if value is not None:
            conditions.append(sql.SQL("{} = %s").format(sql.Identifier(column)))
            params.append(value)
    if genre is not None:
        conditions.append(sql.SQL("%s = ANY(genres)"))
        params.append(genre.lower())

    where = sql.SQL(" WHERE ") + sql.SQL(" AND ").join(conditions) if conditions else sql.SQL("")
    query = sql.SQL("SELECT * FROM {table}{where} ORDER BY id LIMIT %s OFFSET %s").format(
        table=sql.Identifier(table), where=where
    )
    return conn.execute(query, [*params, limit, offset]).fetchall()  # type: ignore[return-value]


def update(conn: Connection, table: str, row_id: int, values: dict[str, Any]) -> dict[str, Any] | None:
    if not values:
        return get(conn, table, row_id)
    assignments = sql.SQL(", ").join(
        sql.SQL("{} = %s").format(sql.Identifier(column)) for column in values
    )
    query = sql.SQL("UPDATE {table} SET {assignments}, updated_at = now() WHERE id = %s RETURNING *").format(
        table=sql.Identifier(table), assignments=assignments
    )
    return conn.execute(query, [*values.values(), row_id]).fetchone()  # type: ignore[return-value]


def delete(conn: Connection, table: str, row_id: int) -> bool:
    query = sql.SQL("DELETE FROM {table} WHERE id = %s").format(table=sql.Identifier(table))
    return conn.execute(query, (row_id,)).rowcount == 1

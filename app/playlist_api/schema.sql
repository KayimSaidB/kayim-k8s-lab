-- Schéma appliqué à chaque démarrage. Chaque instruction est idempotente
-- (IF NOT EXISTS) : la relancer sur une base déjà initialisée ne fait rien.
--
-- Limite assumée : ce mécanisme sait CRÉER, pas MODIFIER. Le jour où il
-- faudra ajouter une colonne à une table existante, on passera à un vrai
-- outil de migration (Alembic, ou un Job Kubernetes dédié).

CREATE TABLE IF NOT EXISTS artists (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        TEXT        NOT NULL CHECK (length(name) BETWEEN 1 AND 200),
    -- TEXT + CHECK plutôt qu'un type ENUM Postgres : plus simple à faire
    -- évoluer (ajouter 'duo' = modifier une contrainte, pas un type).
    kind        TEXT        NOT NULL DEFAULT 'solo' CHECK (kind IN ('solo', 'group')),
    genres      TEXT[]      NOT NULL DEFAULT '{}',
    country     CHAR(2),    -- code ISO 3166-1 alpha-2, ex. 'FR'
    formed_year SMALLINT    CHECK (formed_year BETWEEN 1900 AND 2100),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tracks (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title        TEXT        NOT NULL CHECK (length(title) BETWEEN 1 AND 300),
    -- ON DELETE RESTRICT : on ne peut pas supprimer un artiste qui a encore
    -- des morceaux (l'API renvoie 409). Évite les suppressions en cascade
    -- surprises.
    artist_id    BIGINT      NOT NULL REFERENCES artists (id) ON DELETE RESTRICT,
    genres       TEXT[]      NOT NULL DEFAULT '{}',
    duration_ms  INTEGER     NOT NULL CHECK (duration_ms > 0),
    popularity   SMALLINT    NOT NULL DEFAULT 0 CHECK (popularity BETWEEN 0 AND 100),
    producer     TEXT,
    release_date DATE,
    explicit     BOOLEAN     NOT NULL DEFAULT false,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Postgres n'indexe PAS automatiquement les clés étrangères.
-- Sans cet index, "les morceaux de l'artiste X" = parcours complet de la table.
CREATE INDEX IF NOT EXISTS tracks_artist_id_idx ON tracks (artist_id);

-- Kinetiq core schema (Phase 0/1 bootstrap)
-- Run via: scripts/seed.sh
-- Order matters: role → database → extension → tables → seed.

-- 1) Role + database ---------------------------------------------------------
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'kinetiq') THEN
    CREATE ROLE kinetiq LOGIN PASSWORD 'kinetiq';
  END IF;
END
$$;

-- (database creation happens in seed.sh against the postgres superuser)

-- 2) Extension ---------------------------------------------------------------
CREATE EXTENSION IF NOT EXISTS vector;

-- 3) Tables -------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS workspaces (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name        TEXT NOT NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS brands (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
  profile     JSONB NOT NULL DEFAULT '{}',          -- BrandProfile (see @kinetiq/brand)
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS channels (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand_id    UUID NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
  platform    TEXT NOT NULL,                          -- youtube | instagram | tiktok
  handle      TEXT NOT NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS topics (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand_id    UUID NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
  name        TEXT NOT NULL,
  source_url  TEXT,
  source_kind TEXT,                                   -- github | hn | news | reddit
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS content_ideas (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  topic_id    UUID NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
  status      TEXT NOT NULL DEFAULT 'discovered',     -- discovered|scored|researched|scripted|rendered|qa|approved|published
  score       FLOAT NOT NULL DEFAULT 0,
  score_meta  JSONB NOT NULL DEFAULT '{}',
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 4) Seed --------------------------------------------------------------------
INSERT INTO workspaces (name) VALUES ('default')
ON CONFLICT DO NOTHING;

INSERT INTO brands (workspace_id, profile)
SELECT id,
       '{"name":"Kinetiq","primaryFont":"JetBrains Mono / Inter","colors":["#0f1117","#22d3ee","#f472b6","#f8fafc"],"terminalTheme":"kinetiq_terminal_v1","captionStyle":"kinetiq_captions_v1","voice":"kinetiq-narrator"}'::jsonb
FROM workspaces WHERE name = 'default'
ON CONFLICT DO NOTHING;

INSERT INTO topics (brand_id, name, source_kind)
SELECT b.id, 'fzf', 'github' FROM brands b, workspaces w WHERE b.workspace_id = w.id AND w.name = 'default'
ON CONFLICT DO NOTHING;

INSERT INTO topics (brand_id, name, source_kind)
SELECT b.id, 'zoxide', 'github' FROM brands b, workspaces w WHERE b.workspace_id = w.id AND w.name = 'default'
ON CONFLICT DO NOTHING;
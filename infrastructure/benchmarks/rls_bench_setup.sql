CREATE TABLE items (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), workspace_id uuid NOT NULL, status text NOT NULL, created_at timestamptz NOT NULL, payload text);
INSERT INTO items (workspace_id, status, created_at, payload)
SELECT ('00000000-0000-0000-0000-' || lpad((g % 2000)::text, 12, '0'))::uuid,
       (ARRAY['open','pending','closed'])[1 + (g % 3)],
       now() - (g || ' seconds')::interval, repeat('x', 100)
FROM generate_series(1, 1000000) g;
CREATE INDEX items_ws_created ON items (workspace_id, created_at DESC);
ANALYZE items;
CREATE FUNCTION app_workspace_id() RETURNS uuid LANGUAGE sql STABLE AS $$ SELECT NULLIF(current_setting('app.workspace_id', true), '')::uuid $$;

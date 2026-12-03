-- Creates the RUNTIME database role. Run ONCE as the database owner/superuser, BEFORE the first migration
-- (docker-compose mounts this into /docker-entrypoint-initdb.d). The password below is a LOCAL-DEV value;
-- in any real environment create the role with a secret from your secret manager instead.
--
-- Why a separate role: PostgreSQL Row-Level Security does not apply to superusers or BYPASSRLS roles.
-- The application must therefore never connect as the owner/superuser. This role has neither, cannot
-- change schema, and can only read/write rows that the RLS policies expose for the current request.
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'wasla_app') THEN
    CREATE ROLE wasla_app LOGIN PASSWORD 'wasla_app' NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE;
  END IF;
END $$;
GRANT CONNECT ON DATABASE wasla TO wasla_app;
GRANT USAGE ON SCHEMA public TO wasla_app;
-- Tables/sequences created later by migrations (run as the owner `wasla`) are granted automatically.
ALTER DEFAULT PRIVILEGES FOR ROLE wasla IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO wasla_app;
ALTER DEFAULT PRIVILEGES FOR ROLE wasla IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO wasla_app;

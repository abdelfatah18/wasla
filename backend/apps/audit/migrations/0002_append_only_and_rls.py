from django.db import migrations

FORWARD = """
ALTER TABLE audit_auditlog ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_auditlog FORCE  ROW LEVEL SECURITY;
-- Only SELECT and INSERT policies exist: UPDATE/DELETE are denied by RLS...
CREATE POLICY audit_select ON audit_auditlog FOR SELECT USING (workspace_id = app_workspace_id());
CREATE POLICY audit_insert ON audit_auditlog FOR INSERT WITH CHECK (workspace_id = app_workspace_id());

-- ...and a trigger blocks them for every role (including the owner), plus TRUNCATE.
CREATE FUNCTION audit_block_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'audit_auditlog is append-only' USING ERRCODE = 'insufficient_privilege';
END $$;
CREATE TRIGGER audit_no_update_delete BEFORE UPDATE OR DELETE ON audit_auditlog
  FOR EACH ROW EXECUTE FUNCTION audit_block_mutation();
CREATE TRIGGER audit_no_truncate BEFORE TRUNCATE ON audit_auditlog
  FOR EACH STATEMENT EXECUTE FUNCTION audit_block_mutation();

-- Third layer: the runtime role is not even granted these privileges.
DO $$ BEGIN
  IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'wasla_app') THEN
    REVOKE UPDATE, DELETE, TRUNCATE ON audit_auditlog FROM wasla_app;
  END IF;
END $$;
"""

REVERSE = """
DROP TRIGGER audit_no_truncate ON audit_auditlog; DROP TRIGGER audit_no_update_delete ON audit_auditlog;
DROP FUNCTION audit_block_mutation();
DROP POLICY audit_insert ON audit_auditlog; DROP POLICY audit_select ON audit_auditlog;
ALTER TABLE audit_auditlog NO FORCE ROW LEVEL SECURITY; ALTER TABLE audit_auditlog DISABLE ROW LEVEL SECURITY;
"""


class Migration(migrations.Migration):
    dependencies = [("audit", "0001_initial"), ("workspaces", "0002_row_level_security")]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]

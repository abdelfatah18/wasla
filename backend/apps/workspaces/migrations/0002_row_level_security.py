from django.db import migrations

FORWARD = """
CREATE FUNCTION app_user_id() RETURNS uuid LANGUAGE sql STABLE
  AS $$ SELECT NULLIF(current_setting('app.user_id', true), '')::uuid $$;
CREATE FUNCTION app_workspace_id() RETURNS uuid LANGUAGE sql STABLE
  AS $$ SELECT NULLIF(current_setting('app.workspace_id', true), '')::uuid $$;
CREATE FUNCTION app_invite_hash() RETURNS text LANGUAGE sql STABLE
  AS $$ SELECT NULLIF(current_setting('app.invite_hash', true), '') $$;

-- FORCE: policies also apply to the table owner. Superusers/BYPASSRLS roles are the only exemption,
-- so the application must never connect as one (verified by a test and documented in DEPLOYMENT.md).
ALTER TABLE workspaces_workspace  ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspaces_workspace  FORCE  ROW LEVEL SECURITY;
ALTER TABLE workspaces_membership ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspaces_membership FORCE  ROW LEVEL SECURITY;
ALTER TABLE workspaces_invitation ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspaces_invitation FORCE  ROW LEVEL SECURITY;

-- workspace: visible to its members; creatable only by the creating user; no DELETE policy (deny).
CREATE POLICY ws_select ON workspaces_workspace FOR SELECT USING (
  id = app_workspace_id()
  OR id IN (SELECT workspace_id FROM workspaces_membership WHERE user_id = app_user_id()));
CREATE POLICY ws_insert ON workspaces_workspace FOR INSERT WITH CHECK (created_by_id = app_user_id());
CREATE POLICY ws_update ON workspaces_workspace FOR UPDATE
  USING (id = app_workspace_id()) WITH CHECK (id = app_workspace_id());

-- membership: a user may read their own rows (to discover their workspaces); all writes are workspace-scoped.
CREATE POLICY mem_select ON workspaces_membership FOR SELECT
  USING (workspace_id = app_workspace_id() OR user_id = app_user_id());
CREATE POLICY mem_insert ON workspaces_membership FOR INSERT WITH CHECK (workspace_id = app_workspace_id());
CREATE POLICY mem_update ON workspaces_membership FOR UPDATE
  USING (workspace_id = app_workspace_id()) WITH CHECK (workspace_id = app_workspace_id());
CREATE POLICY mem_delete ON workspaces_membership FOR DELETE USING (workspace_id = app_workspace_id());

-- invitation: workspace-scoped, plus lookup of exactly one row by the secret token hash while accepting.
CREATE POLICY inv_select ON workspaces_invitation FOR SELECT
  USING (workspace_id = app_workspace_id() OR token_hash = app_invite_hash());
CREATE POLICY inv_insert ON workspaces_invitation FOR INSERT WITH CHECK (workspace_id = app_workspace_id());
CREATE POLICY inv_update ON workspaces_invitation FOR UPDATE
  USING (workspace_id = app_workspace_id() OR token_hash = app_invite_hash())
  WITH CHECK (workspace_id = app_workspace_id());
CREATE POLICY inv_delete ON workspaces_invitation FOR DELETE USING (workspace_id = app_workspace_id());
"""

REVERSE = """
DROP POLICY inv_delete ON workspaces_invitation; DROP POLICY inv_update ON workspaces_invitation;
DROP POLICY inv_insert ON workspaces_invitation; DROP POLICY inv_select ON workspaces_invitation;
DROP POLICY mem_delete ON workspaces_membership; DROP POLICY mem_update ON workspaces_membership;
DROP POLICY mem_insert ON workspaces_membership; DROP POLICY mem_select ON workspaces_membership;
DROP POLICY ws_update ON workspaces_workspace; DROP POLICY ws_insert ON workspaces_workspace;
DROP POLICY ws_select ON workspaces_workspace;
ALTER TABLE workspaces_invitation NO FORCE ROW LEVEL SECURITY; ALTER TABLE workspaces_invitation DISABLE ROW LEVEL SECURITY;
ALTER TABLE workspaces_membership NO FORCE ROW LEVEL SECURITY; ALTER TABLE workspaces_membership DISABLE ROW LEVEL SECURITY;
ALTER TABLE workspaces_workspace NO FORCE ROW LEVEL SECURITY; ALTER TABLE workspaces_workspace DISABLE ROW LEVEL SECURITY;
DROP FUNCTION app_invite_hash(); DROP FUNCTION app_workspace_id(); DROP FUNCTION app_user_id();
"""


class Migration(migrations.Migration):
    dependencies = [("workspaces", "0001_initial")]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]

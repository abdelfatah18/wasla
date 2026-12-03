import { useEffect } from "react";
import { useIntl } from "react-intl";
import { NavLink, Navigate, Outlet, useNavigate, useParams } from "react-router-dom";

import { Button, Spinner } from "../../components/ui/Button";
import { LanguageSwitcher } from "../../components/ui/LanguageSwitcher";
import { SelectField } from "../../components/ui/SelectField";
import { useLogout } from "../auth/api";
import { useWorkspaces } from "./api";
import { LAST_WS_KEY } from "./AppHome";
import { isAdmin } from "./roles";
import { VerifyBanner } from "./VerifyBanner";

export function WorkspaceLayout() {
  const intl = useIntl();
  const { workspaceId = "" } = useParams();
  const navigate = useNavigate();
  const list = useWorkspaces();
  const logout = useLogout();
  const current = list.data?.find((w) => w.id === workspaceId);

  useEffect(() => {
    if (current) {
      try {
        localStorage.setItem(LAST_WS_KEY, current.id);
      } catch {
        /* storage unavailable */
      }
    }
  }, [current]);

  if (list.isPending)
    return (
      <div className="flex min-h-screen items-center justify-center">
        <Spinner label={intl.formatMessage({ id: "common.loading" })} />
      </div>
    );
  // not a member (or doesn't exist): the API answers 404 for both, so do the UI
  if (!current) return <Navigate to="/app" replace />;

  const link = ({ isActive }: { isActive: boolean }) =>
    `rounded-lg px-3 py-2 text-sm font-medium ${isActive ? "bg-brand-50 text-brand-700" : "text-muted hover:bg-canvas"}`;

  return (
    <div className="min-h-screen">
      <header className="bg-navy-900 text-white">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-4">
            <p className="text-lg font-bold">{intl.formatMessage({ id: "brand.name" })}</p>
            <div className="text-ink">
              <SelectField
                hideLabel
                label={intl.formatMessage({ id: "ws.switch" })}
                value={workspaceId}
                onChange={(e) => (e.target.value === "__new" ? navigate("/onboarding") : navigate(`/w/${e.target.value}`))}
              >
                {list.data!.map((w) => (
                  <option key={w.id} value={w.id}>
                    {w.name}
                  </option>
                ))}
                <option value="__new">+ {intl.formatMessage({ id: "ws.new" })}</option>
              </SelectField>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <LanguageSwitcher />
            <Button variant="secondary" loading={logout.isPending} onClick={() => logout.mutate(undefined, { onSuccess: () => navigate("/login", { replace: true }) })}>
              {intl.formatMessage({ id: "common.logout" })}
            </Button>
          </div>
        </div>
      </header>
      <nav aria-label="workspace" className="border-b border-line/40 bg-surface">
        <div className="mx-auto flex max-w-5xl gap-1 overflow-x-auto px-4 py-2">
          <NavLink end to={`/w/${workspaceId}`} className={link}>
            {intl.formatMessage({ id: "nav.overview" })}
          </NavLink>
          <NavLink to={`/w/${workspaceId}/members`} className={link}>
            {intl.formatMessage({ id: "nav.members" })}
          </NavLink>
          <NavLink to={`/w/${workspaceId}/settings`} className={link}>
            {intl.formatMessage({ id: "nav.settings" })}
          </NavLink>
          {isAdmin(current.my_role) && (
            <NavLink to={`/w/${workspaceId}/audit`} className={link}>
              {intl.formatMessage({ id: "nav.audit" })}
            </NavLink>
          )}
        </div>
      </nav>
      <main className="mx-auto max-w-5xl space-y-4 px-4 py-6">
        <VerifyBanner />
        <Outlet context={{ workspace: current }} />
      </main>
    </div>
  );
}

import { useIntl } from "react-intl";
import { Navigate } from "react-router-dom";

import { Spinner } from "../../components/ui/Button";
import { useWorkspaces } from "./api";

export const LAST_WS_KEY = "wasla.lastWorkspace";

/** /app: send the user to their last workspace, the first one, or onboarding. */
export function AppHome() {
  const intl = useIntl();
  const list = useWorkspaces();
  if (list.isPending)
    return (
      <div className="flex min-h-screen items-center justify-center">
        <Spinner label={intl.formatMessage({ id: "common.loading" })} />
      </div>
    );
  const workspaces = list.data ?? [];
  if (workspaces.length === 0) return <Navigate to="/onboarding" replace />;
  let last: string | null = null;
  try {
    last = localStorage.getItem(LAST_WS_KEY);
  } catch {
    /* storage unavailable: fall back to the first workspace */
  }
  const target = workspaces.find((w) => w.id === last) ?? workspaces[0]!;
  return <Navigate to={`/w/${target.id}`} replace />;
}

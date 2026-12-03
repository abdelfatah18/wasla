import type { ReactNode } from "react";
import { useIntl } from "react-intl";
import { Navigate, useLocation } from "react-router-dom";

import { Spinner } from "../../components/ui/Button";
import { useMe } from "./api";

export function RequireAuth({ children }: { children: ReactNode }) {
  const me = useMe();
  const location = useLocation();
  const intl = useIntl();
  if (me.isPending)
    return (
      <div className="flex min-h-screen items-center justify-center">
        <Spinner label={intl.formatMessage({ id: "common.loading" })} />
      </div>
    );
  if (!me.data) return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />;
  return <>{children}</>;
}

import { useIntl } from "react-intl";
import { Link, useNavigate, useSearchParams } from "react-router-dom";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { AuthLayout } from "../auth/AuthLayout";
import { errorMessage } from "../auth/errors";
import { useAcceptInvitation } from "./api";

export default function AcceptInvitePage() {
  const intl = useIntl();
  const [params] = useSearchParams();
  const token = params.get("token");
  const navigate = useNavigate();
  const accept = useAcceptInvitation();

  return (
    <AuthLayout title={intl.formatMessage({ id: "accept.title" })}>
      <div className="space-y-4">
        {!token ? (
          <Alert variant="danger">{intl.formatMessage({ id: "accept.missing" })}</Alert>
        ) : accept.isSuccess ? (
          <>
            <Alert variant="success">{intl.formatMessage({ id: "accept.done" })}</Alert>
            <Button onClick={() => navigate(`/w/${accept.data?.workspace_id}`, { replace: true })}>
              {intl.formatMessage({ id: "accept.open" })}
            </Button>
          </>
        ) : (
          <>
            <p className="text-sm text-muted">{intl.formatMessage({ id: "accept.body" })}</p>
            {accept.isError && <Alert variant="danger">{errorMessage(intl, accept.error)}</Alert>}
            <Button loading={accept.isPending} onClick={() => accept.mutate(token)}>
              {intl.formatMessage({ id: "accept.submit" })}
            </Button>
          </>
        )}
        <Link to="/app" className="block text-sm font-medium text-brand-700 underline">
          {intl.formatMessage({ id: "nav.overview" })}
        </Link>
      </div>
    </AuthLayout>
  );
}

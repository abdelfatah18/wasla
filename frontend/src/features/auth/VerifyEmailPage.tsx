import { useEffect, useRef } from "react";
import { useIntl } from "react-intl";
import { Link, useSearchParams } from "react-router-dom";

import { Alert } from "../../components/ui/Alert";
import { Spinner } from "../../components/ui/Button";
import { useVerifyEmail } from "./api";
import { AuthLayout } from "./AuthLayout";
import { errorMessage, isInvalidToken } from "./errors";

export function VerifyEmailPage() {
  const intl = useIntl();
  const [params] = useSearchParams();
  const uid = params.get("uid");
  const token = params.get("token");
  const verify = useVerifyEmail();
  const started = useRef(false);

  useEffect(() => {
    if (uid && token && !started.current) {
      started.current = true; // links are single-use: never fire twice (React StrictMode)
      verify.mutate({ uid, token });
    }
  }, [uid, token, verify]);

  let body;
  if (!uid || !token) body = <Alert variant="danger">{intl.formatMessage({ id: "verify.missingLink" })}</Alert>;
  else if (verify.isSuccess) body = <Alert variant="success">{intl.formatMessage({ id: "verify.success" })}</Alert>;
  else if (verify.isError)
    body = (
      <Alert variant="danger">
        {isInvalidToken(verify.error) ? intl.formatMessage({ id: "error.invalidToken" }) : errorMessage(intl, verify.error)}
      </Alert>
    );
  else
    body = (
      <p className="flex items-center gap-2 text-sm text-muted">
        <Spinner label={intl.formatMessage({ id: "common.loading" })} />
        {intl.formatMessage({ id: "verify.loading" })}
      </p>
    );

  return (
    <AuthLayout title={intl.formatMessage({ id: "verify.title" })}>
      <div className="space-y-4">
        {body}
        <Link to="/app" className="text-sm font-medium text-brand-700 underline">
          {intl.formatMessage({ id: "common.backToLogin" })}
        </Link>
      </div>
    </AuthLayout>
  );
}

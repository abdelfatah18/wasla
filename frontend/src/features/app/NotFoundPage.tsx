import { useIntl } from "react-intl";
import { Link } from "react-router-dom";

import { AuthLayout } from "../auth/AuthLayout";

export function NotFoundPage() {
  const intl = useIntl();
  return (
    <AuthLayout title={intl.formatMessage({ id: "notFound.title" })}>
      <p className="mb-4 text-muted">{intl.formatMessage({ id: "notFound.body" })}</p>
      <Link to="/login" className="text-sm font-medium text-brand-700 underline">
        {intl.formatMessage({ id: "common.backToLogin" })}
      </Link>
    </AuthLayout>
  );
}

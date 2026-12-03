import { useIntl } from "react-intl";
import { useNavigate } from "react-router-dom";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { LanguageSwitcher } from "../../components/ui/LanguageSwitcher";
import { useLogout, useMe, useResendVerification } from "../auth/api";
import { errorMessage } from "../auth/errors";

export function DashboardPage() {
  const intl = useIntl();
  const navigate = useNavigate();
  const me = useMe();
  const logout = useLogout();
  const resend = useResendVerification();
  const user = me.data;
  if (!user) return null;

  return (
    <div className="min-h-screen">
      <header className="bg-navy-900 text-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <p className="text-lg font-bold">{intl.formatMessage({ id: "brand.name" })}</p>
          <div className="flex items-center gap-2">
            <LanguageSwitcher />
            <Button
              variant="secondary"
              loading={logout.isPending}
              onClick={() => logout.mutate(undefined, { onSuccess: () => navigate("/login", { replace: true }) })}
            >
              {intl.formatMessage({ id: "common.logout" })}
            </Button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-5xl space-y-4 px-4 py-8">
        <h1 className="text-2xl font-semibold text-navy-900">
          {intl.formatMessage({ id: "app.welcome" }, { name: user.name })}
        </h1>
        {!user.email_verified && (
          <Alert variant="warning" title={intl.formatMessage({ id: "app.unverifiedTitle" })}>
            <p>{intl.formatMessage({ id: "app.unverifiedBody" }, { email: user.email })}</p>
            <Button variant="ghost" className="mt-2" loading={resend.isPending} onClick={() => resend.mutate()}>
              {intl.formatMessage({ id: "app.resend" })}
            </Button>
            {resend.isSuccess && <p className="font-medium">{intl.formatMessage({ id: "app.resent" })}</p>}
            {resend.isError && <p className="font-medium">{errorMessage(intl, resend.error)}</p>}
          </Alert>
        )}
        <Card>
          <p className="text-muted">{intl.formatMessage({ id: "app.placeholder" })}</p>
        </Card>
      </main>
    </div>
  );
}

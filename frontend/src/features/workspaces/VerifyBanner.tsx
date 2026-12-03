import { useIntl } from "react-intl";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { useMe, useResendVerification } from "../auth/api";
import { errorMessage } from "../auth/errors";

export function VerifyBanner() {
  const intl = useIntl();
  const me = useMe();
  const resend = useResendVerification();
  const user = me.data;
  if (!user || user.email_verified) return null;
  return (
    <Alert variant="warning" title={intl.formatMessage({ id: "app.unverifiedTitle" })}>
      <p>{intl.formatMessage({ id: "app.unverifiedBody" }, { email: user.email })}</p>
      <Button variant="ghost" className="mt-2" loading={resend.isPending} onClick={() => resend.mutate()}>
        {intl.formatMessage({ id: "app.resend" })}
      </Button>
      {resend.isSuccess && <p className="font-medium">{intl.formatMessage({ id: "app.resent" })}</p>}
      {resend.isError && <p className="font-medium">{errorMessage(intl, resend.error)}</p>}
    </Alert>
  );
}

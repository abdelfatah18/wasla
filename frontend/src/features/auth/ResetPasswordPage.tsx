import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { useIntl } from "react-intl";
import { Link, useSearchParams } from "react-router-dom";
import { z } from "zod";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { useConfirmReset } from "./api";
import { AuthLayout } from "./AuthLayout";
import { applyServerErrors, errorMessage, isInvalidToken } from "./errors";
import { PASSWORD_MIN, passwordRule } from "./forms";

export function ResetPasswordPage() {
  const intl = useIntl();
  const [params] = useSearchParams();
  const uid = params.get("uid");
  const token = params.get("token");
  const confirm = useConfirmReset();
  const [formError, setFormError] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const schema = useMemo(() => z.object({ new_password: passwordRule(intl) }), [intl]);
  type Values = z.infer<typeof schema>;
  const { register, handleSubmit, setError, formState } = useForm<Values>({ resolver: zodResolver(schema) });
  const title = intl.formatMessage({ id: "reset.title" });

  if (!uid || !token) {
    return (
      <AuthLayout title={title}>
        <div className="space-y-4">
          <Alert variant="danger">{intl.formatMessage({ id: "reset.missingLink" })}</Alert>
          <Link to="/forgot-password" className="text-sm font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "forgot.submit" })}
          </Link>
        </div>
      </AuthLayout>
    );
  }

  const onSubmit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      await confirm.mutateAsync({ uid, token, ...values });
      setDone(true);
    } catch (e) {
      if (isInvalidToken(e)) return setFormError(intl.formatMessage({ id: "error.invalidToken" }));
      const leftovers = applyServerErrors(e, setError, ["new_password"]);
      if (leftovers.length) setFormError(leftovers.join(" "));
      else if ((e as { code?: string }).code !== "validation_error") setFormError(errorMessage(intl, e));
    }
  });

  return (
    <AuthLayout title={title}>
      {done ? (
        <div className="space-y-4">
          <Alert variant="success">{intl.formatMessage({ id: "reset.doneBody" })}</Alert>
          <Link to="/login" className="text-sm font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "login.submit" })}
          </Link>
        </div>
      ) : (
        <form onSubmit={onSubmit} noValidate className="space-y-4">
          {formError && <Alert variant="danger">{formError}</Alert>}
          <Field
            label={intl.formatMessage({ id: "common.password" })}
            type="password"
            autoComplete="new-password"
            dir="ltr"
            hint={intl.formatMessage({ id: "register.passwordHint" }, { min: PASSWORD_MIN })}
            error={formState.errors.new_password?.message}
            {...register("new_password")}
          />
          <Button type="submit" loading={confirm.isPending} className="w-full">
            {intl.formatMessage({ id: "reset.submit" })}
          </Button>
        </form>
      )}
    </AuthLayout>
  );
}

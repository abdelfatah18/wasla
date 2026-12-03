import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { useIntl } from "react-intl";
import { Link } from "react-router-dom";
import { z } from "zod";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { useRequestReset } from "./api";
import { AuthLayout } from "./AuthLayout";
import { errorMessage } from "./errors";
import { emailRule } from "./forms";

export function ForgotPasswordPage() {
  const intl = useIntl();
  const request = useRequestReset();
  const [formError, setFormError] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const schema = useMemo(() => z.object({ email: emailRule(intl) }), [intl]);
  type Values = z.infer<typeof schema>;
  const { register, handleSubmit, formState } = useForm<Values>({ resolver: zodResolver(schema) });

  const onSubmit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      await request.mutateAsync(values);
      setDone(true);
    } catch (e) {
      setFormError(errorMessage(intl, e));
    }
  });

  return (
    <AuthLayout title={intl.formatMessage({ id: "forgot.title" })}>
      {done ? (
        <div className="space-y-4">
          <Alert variant="success">{intl.formatMessage({ id: "forgot.doneBody" })}</Alert>
          <Link to="/login" className="text-sm font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "common.backToLogin" })}
          </Link>
        </div>
      ) : (
        <form onSubmit={onSubmit} noValidate className="space-y-4">
          <p className="text-sm text-muted">{intl.formatMessage({ id: "forgot.body" })}</p>
          {formError && <Alert variant="danger">{formError}</Alert>}
          <Field
            label={intl.formatMessage({ id: "common.email" })}
            type="email"
            autoComplete="email"
            dir="ltr"
            error={formState.errors.email?.message}
            {...register("email")}
          />
          <Button type="submit" loading={request.isPending} className="w-full">
            {intl.formatMessage({ id: "forgot.submit" })}
          </Button>
          <Link to="/login" className="block text-sm font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "common.backToLogin" })}
          </Link>
        </form>
      )}
    </AuthLayout>
  );
}

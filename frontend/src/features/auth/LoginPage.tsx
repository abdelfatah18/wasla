import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { useIntl } from "react-intl";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { z } from "zod";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { useLogin, useMe } from "./api";
import { AuthLayout } from "./AuthLayout";
import { errorMessage } from "./errors";
import { emailRule, requiredText } from "./forms";

export function LoginPage() {
  const intl = useIntl();
  const navigate = useNavigate();
  const location = useLocation();
  const me = useMe();
  const login = useLogin();
  const [formError, setFormError] = useState<string | null>(null);
  const schema = useMemo(() => z.object({ email: emailRule(intl), password: requiredText(intl) }), [intl]);
  type Values = z.infer<typeof schema>;
  const { register, handleSubmit, formState } = useForm<Values>({ resolver: zodResolver(schema) });

  if (me.data) return <Navigate to="/app" replace />;
  const from = (location.state as { from?: string } | null)?.from ?? "/app";

  const onSubmit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      await login.mutateAsync(values);
      navigate(from, { replace: true });
    } catch (e) {
      setFormError(errorMessage(intl, e));
    }
  });

  return (
    <AuthLayout title={intl.formatMessage({ id: "login.title" })}>
      <form onSubmit={onSubmit} noValidate className="space-y-4">
        {formError && <Alert variant="danger">{formError}</Alert>}
        <Field
          label={intl.formatMessage({ id: "common.email" })}
          type="email"
          autoComplete="email"
          dir="ltr"
          error={formState.errors.email?.message}
          {...register("email")}
        />
        <Field
          label={intl.formatMessage({ id: "common.password" })}
          type="password"
          autoComplete="current-password"
          dir="ltr"
          error={formState.errors.password?.message}
          {...register("password")}
        />
        <Button type="submit" loading={login.isPending} className="w-full">
          {intl.formatMessage({ id: "login.submit" })}
        </Button>
        <p className="text-sm">
          <Link to="/forgot-password" className="font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "login.forgot" })}
          </Link>
        </p>
        <p className="text-sm text-muted">
          {intl.formatMessage({ id: "login.noAccount" })}{" "}
          <Link to="/register" className="font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "login.createAccount" })}
          </Link>
        </p>
      </form>
    </AuthLayout>
  );
}

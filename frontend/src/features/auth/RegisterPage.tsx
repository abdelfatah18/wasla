import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { useIntl } from "react-intl";
import { Link } from "react-router-dom";
import { z } from "zod";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { useLocale } from "../../i18n/locale";
import { useRegister } from "./api";
import { AuthLayout } from "./AuthLayout";
import { applyServerErrors, errorMessage } from "./errors";
import { emailRule, PASSWORD_MIN, passwordRule, requiredText } from "./forms";

export function RegisterPage() {
  const intl = useIntl();
  const { locale } = useLocale();
  const registerUser = useRegister();
  const [formError, setFormError] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const schema = useMemo(
    () => z.object({ name: requiredText(intl), email: emailRule(intl), password: passwordRule(intl) }),
    [intl],
  );
  type Values = z.infer<typeof schema>;
  const { register, handleSubmit, setError, formState } = useForm<Values>({ resolver: zodResolver(schema) });

  const onSubmit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      await registerUser.mutateAsync({ ...values, locale });
      setDone(true);
    } catch (e) {
      const leftovers = applyServerErrors(e, setError, ["name", "email", "password"]);
      setFormError(leftovers.length ? leftovers.join(" ") : errorMessage(intl, e));
      if (leftovers.length === 0 && (e as { code?: string }).code === "validation_error") setFormError(null);
    }
  });

  if (done) {
    return (
      <AuthLayout title={intl.formatMessage({ id: "register.doneTitle" })}>
        <div className="space-y-4">
          <Alert variant="success">{intl.formatMessage({ id: "register.doneBody" })}</Alert>
          <Link to="/login" className="text-sm font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "common.backToLogin" })}
          </Link>
        </div>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout title={intl.formatMessage({ id: "register.title" })}>
      <form onSubmit={onSubmit} noValidate className="space-y-4">
        {formError && <Alert variant="danger">{formError}</Alert>}
        <Field
          label={intl.formatMessage({ id: "common.name" })}
          autoComplete="name"
          error={formState.errors.name?.message}
          {...register("name")}
        />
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
          autoComplete="new-password"
          dir="ltr"
          hint={intl.formatMessage({ id: "register.passwordHint" }, { min: PASSWORD_MIN })}
          error={formState.errors.password?.message}
          {...register("password")}
        />
        <Button type="submit" loading={registerUser.isPending} className="w-full">
          {intl.formatMessage({ id: "register.submit" })}
        </Button>
        <p className="text-sm text-muted">
          {intl.formatMessage({ id: "register.hasAccount" })}{" "}
          <Link to="/login" className="font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "login.submit" })}
          </Link>
        </p>
      </form>
    </AuthLayout>
  );
}

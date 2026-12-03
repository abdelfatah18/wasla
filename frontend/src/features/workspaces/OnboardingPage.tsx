import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { useIntl } from "react-intl";
import { Link, useNavigate } from "react-router-dom";
import { z } from "zod";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { LanguageSwitcher } from "../../components/ui/LanguageSwitcher";
import { SelectField } from "../../components/ui/SelectField";
import { useLocale } from "../../i18n/locale";
import { useLogout, useMe } from "../auth/api";
import { applyServerErrors, errorMessage } from "../auth/errors";
import { requiredText } from "../auth/forms";
import { useCreateWorkspace, useWorkspaces } from "./api";
import { VerifyBanner } from "./VerifyBanner";

const ZONES = ["Africa/Cairo", "Asia/Riyadh", "Asia/Dubai", "Asia/Kuwait", "Asia/Qatar", "Europe/London", "UTC"];

export function OnboardingPage() {
  const intl = useIntl();
  const { locale } = useLocale();
  const navigate = useNavigate();
  const me = useMe();
  const workspaces = useWorkspaces();
  const create = useCreateWorkspace();
  const logout = useLogout();
  const [formError, setFormError] = useState<string | null>(null);
  const schema = useMemo(
    () => z.object({ name: requiredText(intl), industry: z.string().trim().max(100), timezone: z.string(), default_locale: z.enum(["ar", "en"]) }),
    [intl],
  );
  type Values = z.infer<typeof schema>;
  const { register, handleSubmit, setError, formState } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: { name: "", industry: "", timezone: "Africa/Cairo", default_locale: locale },
  });
  const verified = me.data?.email_verified ?? false;
  const hasWorkspaces = (workspaces.data?.length ?? 0) > 0;

  const onSubmit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      const ws = await create.mutateAsync(values);
      if (ws) navigate(`/w/${ws.id}`, { replace: true });
    } catch (e) {
      const leftovers = applyServerErrors(e, setError, ["name", "industry", "timezone", "default_locale"]);
      const known = (e as { code?: string }).code === "validation_error";
      if (leftovers.length) setFormError(leftovers.join(" "));
      else if (!known) setFormError(errorMessage(intl, e));
    }
  });

  return (
    <main className="mx-auto flex min-h-screen max-w-lg flex-col justify-center gap-6 px-4 py-10">
      <header className="flex items-center justify-between">
        <p className="text-2xl font-bold text-navy-900">{intl.formatMessage({ id: "brand.name" })}</p>
        <div className="flex items-center gap-2">
          <LanguageSwitcher />
          <Button variant="secondary" onClick={() => logout.mutate(undefined, { onSuccess: () => navigate("/login", { replace: true }) })}>
            {intl.formatMessage({ id: "common.logout" })}
          </Button>
        </div>
      </header>
      <div className="rounded-card border border-line/40 bg-surface p-6 shadow-sm">
        <h1 className="text-xl font-semibold text-navy-900">{intl.formatMessage({ id: "onboarding.title" })}</h1>
        <p className="mb-5 mt-1 text-sm text-muted">{intl.formatMessage({ id: "onboarding.body" })}</p>
        {!verified ? (
          <div className="space-y-3">
            <Alert variant="info">{intl.formatMessage({ id: "onboarding.verifyFirst" })}</Alert>
            <VerifyBanner />
          </div>
        ) : (
          <form onSubmit={onSubmit} noValidate className="space-y-4">
            {formError && <Alert variant="danger">{formError}</Alert>}
            <Field label={intl.formatMessage({ id: "onboarding.name" })} error={formState.errors.name?.message} {...register("name")} />
            <Field label={intl.formatMessage({ id: "onboarding.industry" })} error={formState.errors.industry?.message} {...register("industry")} />
            <SelectField label={intl.formatMessage({ id: "onboarding.timezone" })} {...register("timezone")}>
              {ZONES.map((z) => (
                <option key={z} value={z}>
                  {z}
                </option>
              ))}
            </SelectField>
            <SelectField label={intl.formatMessage({ id: "onboarding.language" })} {...register("default_locale")}>
              <option value="ar">{intl.formatMessage({ id: "lang.ar" })}</option>
              <option value="en">{intl.formatMessage({ id: "lang.en" })}</option>
            </SelectField>
            <Button type="submit" loading={create.isPending} className="w-full">
              {intl.formatMessage({ id: "onboarding.submit" })}
            </Button>
          </form>
        )}
        {hasWorkspaces && (
          <Link to="/app" className="mt-4 block text-sm font-medium text-brand-700 underline">
            {intl.formatMessage({ id: "nav.overview" })}
          </Link>
        )}
      </div>
    </main>
  );
}

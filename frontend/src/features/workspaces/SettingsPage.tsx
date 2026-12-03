import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { useIntl } from "react-intl";
import { z } from "zod";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { Field } from "../../components/ui/Field";
import { SelectField } from "../../components/ui/SelectField";
import { applyServerErrors, errorMessage } from "../auth/errors";
import { requiredText } from "../auth/forms";
import { useUpdateWorkspace } from "./api";
import { isAdmin } from "./roles";
import { useWorkspace } from "./useWorkspace";

const ZONES = ["Africa/Cairo", "Asia/Riyadh", "Asia/Dubai", "Asia/Kuwait", "Asia/Qatar", "Europe/London", "UTC"];

export default function SettingsPage() {
  const intl = useIntl();
  const ws = useWorkspace();
  const update = useUpdateWorkspace(ws.id);
  const editable = isAdmin(ws.my_role);
  const [msg, setMsg] = useState<{ kind: "danger" | "success"; text: string } | null>(null);
  const schema = useMemo(
    () => z.object({ name: requiredText(intl), industry: z.string().trim().max(100), timezone: z.string(), default_locale: z.enum(["ar", "en"]) }),
    [intl],
  );
  type Values = z.infer<typeof schema>;
  const { register, handleSubmit, setError, formState } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: { name: ws.name, industry: ws.industry ?? "", timezone: ws.timezone ?? "Africa/Cairo", default_locale: ws.default_locale ?? "ar" },
  });
  const zones = ZONES.includes(ws.timezone ?? "") ? ZONES : [ws.timezone ?? "UTC", ...ZONES];

  const onSubmit = handleSubmit(async (values) => {
    setMsg(null);
    try {
      await update.mutateAsync(values);
      setMsg({ kind: "success", text: intl.formatMessage({ id: "settings.saved" }) });
    } catch (e) {
      const leftovers = applyServerErrors(e, setError, ["name", "industry", "timezone", "default_locale"]);
      if (leftovers.length) setMsg({ kind: "danger", text: leftovers.join(" ") });
      else if ((e as { code?: string }).code !== "validation_error") setMsg({ kind: "danger", text: errorMessage(intl, e) });
    }
  });

  return (
    <>
      <h1 className="text-2xl font-semibold text-navy-900">{intl.formatMessage({ id: "settings.title" })}</h1>
      {!editable && <Alert variant="info">{intl.formatMessage({ id: "settings.readonly" })}</Alert>}
      {msg && <Alert variant={msg.kind}>{msg.text}</Alert>}
      <Card>
        <form onSubmit={onSubmit} noValidate className="max-w-lg space-y-4">
          <fieldset disabled={!editable || update.isPending} className="space-y-4">
            <Field label={intl.formatMessage({ id: "onboarding.name" })} error={formState.errors.name?.message} {...register("name")} />
            <Field label={intl.formatMessage({ id: "onboarding.industry" })} error={formState.errors.industry?.message} {...register("industry")} />
            <SelectField label={intl.formatMessage({ id: "onboarding.timezone" })} {...register("timezone")}>
              {zones.map((z) => (
                <option key={z} value={z}>
                  {z}
                </option>
              ))}
            </SelectField>
            <SelectField label={intl.formatMessage({ id: "onboarding.language" })} {...register("default_locale")}>
              <option value="ar">{intl.formatMessage({ id: "lang.ar" })}</option>
              <option value="en">{intl.formatMessage({ id: "lang.en" })}</option>
            </SelectField>
            <p className="text-sm text-muted">
              {intl.formatMessage({ id: "settings.region" })}: {intl.formatMessage({ id: "settings.region.eg" })}
            </p>
          </fieldset>
          {editable && (
            <Button type="submit" loading={update.isPending}>
              {intl.formatMessage({ id: "settings.save" })}
            </Button>
          )}
        </form>
      </Card>
    </>
  );
}

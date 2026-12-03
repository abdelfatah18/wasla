import type { ReactNode } from "react";
import { useIntl } from "react-intl";

import { Card } from "../../components/ui/Card";
import { LanguageSwitcher } from "../../components/ui/LanguageSwitcher";

export function AuthLayout({ title, children }: { title: string; children: ReactNode }) {
  const intl = useIntl();
  return (
    <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center gap-6 px-4 py-10">
      <header className="flex items-center justify-between">
        <div>
          <p className="text-2xl font-bold text-navy-900">{intl.formatMessage({ id: "brand.name" })}</p>
          <p className="text-sm text-muted">{intl.formatMessage({ id: "brand.tagline" })}</p>
        </div>
        <LanguageSwitcher />
      </header>
      <Card>
        <h1 className="mb-5 text-xl font-semibold text-navy-900">{title}</h1>
        {children}
      </Card>
    </main>
  );
}

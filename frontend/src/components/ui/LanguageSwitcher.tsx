import { useIntl } from "react-intl";

import { useLocale } from "../../i18n/locale";

export function LanguageSwitcher() {
  const { locale, setLocale } = useLocale();
  const intl = useIntl();
  const next = locale === "ar" ? "en" : "ar";
  return (
    <button
      type="button"
      onClick={() => setLocale(next)}
      lang={next}
      aria-label={intl.formatMessage({ id: "lang.switch" })}
      className="min-h-11 rounded-lg px-3 text-sm font-medium text-brand-700 hover:bg-brand-50"
    >
      {intl.formatMessage({ id: next === "ar" ? "lang.ar" : "lang.en" })}
    </button>
  );
}

import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { IntlProvider } from "react-intl";

import { messages } from "./messages";

export type Locale = "ar" | "en";
export const STORAGE_KEY = "wasla.locale";
export const DEFAULT_LOCALE: Locale = "ar";
// Western digits (0-9) in Arabic UI by default; a per-user digit setting can come later.
const INTL_TAG: Record<Locale, string> = { ar: "ar-EG-u-nu-latn", en: "en" };

let current: Locale = DEFAULT_LOCALE;
export const getCurrentLocale = () => current;

export function readStoredLocale(): Locale {
  try {
    const v = localStorage.getItem(STORAGE_KEY);
    return v === "ar" || v === "en" ? v : DEFAULT_LOCALE;
  } catch {
    return DEFAULT_LOCALE;
  }
}

export function applyDocumentLocale(locale: Locale) {
  document.documentElement.lang = locale;
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
}

const Ctx = createContext<{ locale: Locale; setLocale: (l: Locale) => void } | null>(null);

export function LocaleProvider({ children, initial }: { children: ReactNode; initial?: Locale }) {
  const [locale, setLocaleState] = useState<Locale>(initial ?? readStoredLocale());
  current = locale;

  useEffect(() => {
    applyDocumentLocale(locale);
  }, [locale]);

  const setLocale = useCallback((l: Locale) => {
    current = l;
    try {
      localStorage.setItem(STORAGE_KEY, l);
    } catch {
      /* storage can be unavailable (private mode); the preference just won't persist */
    }
    setLocaleState(l);
  }, []);

  const value = useMemo(() => ({ locale, setLocale }), [locale, setLocale]);
  return (
    <Ctx.Provider value={value}>
      <IntlProvider locale={INTL_TAG[locale]} messages={messages[locale]} defaultLocale="en">
        {children}
      </IntlProvider>
    </Ctx.Provider>
  );
}

export function useLocale() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useLocale must be used inside LocaleProvider");
  return v;
}

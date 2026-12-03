import { act } from "@testing-library/react";
import { createElement } from "react";
import { render } from "@testing-library/react";

import { LocaleProvider, type Locale } from "../i18n/locale";

/** The API client reads the active locale from the provider; mount one briefly to set it. */
export function setLocaleForTest(locale: Locale) {
  act(() => {
    render(createElement(LocaleProvider, { initial: locale, children: null })).unmount();
  });
}

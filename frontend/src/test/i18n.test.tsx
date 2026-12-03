import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useIntl } from "react-intl";

import { LanguageSwitcher } from "../components/ui/LanguageSwitcher";
import { LocaleProvider, STORAGE_KEY } from "../i18n/locale";
import { ar, en } from "../i18n/messages";

function Probe() {
  const intl = useIntl();
  return <p>{intl.formatMessage({ id: "login.title" })}</p>;
}

describe("i18n", () => {
  beforeEach(() => localStorage.clear());

  it("ar and en define the same keys with non-empty text", () => {
    expect(Object.keys(ar).sort()).toEqual(Object.keys(en).sort());
    for (const [k, v] of Object.entries({ ...ar })) expect(v.trim(), k).not.toBe("");
  });

  it("Arabic sets lang=ar dir=rtl; switching to English flips to ltr and persists", async () => {
    render(
      <LocaleProvider initial="ar">
        <Probe />
        <LanguageSwitcher />
      </LocaleProvider>,
    );
    expect(document.documentElement.dir).toBe("rtl");
    expect(document.documentElement.lang).toBe("ar");
    expect(screen.getByText(ar["login.title"])).toBeInTheDocument();

    await act(async () => userEvent.click(screen.getByRole("button", { name: ar["lang.switch"] })));
    expect(document.documentElement.dir).toBe("ltr");
    expect(document.documentElement.lang).toBe("en");
    expect(screen.getByText(en["login.title"])).toBeInTheDocument();
    expect(localStorage.getItem(STORAGE_KEY)).toBe("en");
  });

  it("formats ICU plurals/numbers with Western digits in Arabic", () => {
    render(
      <LocaleProvider initial="ar">
        <Probe2 />
      </LocaleProvider>,
    );
    expect(screen.getByTestId("n").textContent).toContain("10");
  });
});

function Probe2() {
  const intl = useIntl();
  return <p data-testid="n">{intl.formatMessage({ id: "error.passwordMin" }, { min: 10 })}</p>;
}

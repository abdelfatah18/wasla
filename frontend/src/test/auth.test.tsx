import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { ar, en } from "../i18n/messages";
import { apiError, empty, json, mockApi, renderApp, USER } from "./helpers";

const signedOut = { "GET /api/v1/auth/me/": apiError(401, "not_authenticated") };
beforeEach(() => {
  document.cookie = "wasla_csrftoken=tok; path=/";
  localStorage.clear();
});

describe("login page", () => {
  it("renders in Arabic RTL by default with localised labels", async () => {
    mockApi(signedOut);
    renderApp("/login");
    expect(await screen.findByRole("heading", { name: ar["login.title"] })).toBeInTheDocument();
    expect(screen.getByLabelText(ar["common.email"])).toBeInTheDocument();
    expect(document.documentElement.dir).toBe("rtl");
  });

  it("shows localised client-side validation and does not call the API", async () => {
    const calls = mockApi(signedOut);
    renderApp("/login");
    await userEvent.click(await screen.findByRole("button", { name: ar["login.submit"] }));
    expect(await screen.findAllByText(ar["error.required"])).toHaveLength(2);
    expect(calls.some((c) => c.method === "POST")).toBe(false);
  });

  it("rejects a malformed email with the localised message", async () => {
    const calls = mockApi(signedOut);
    renderApp("/login", "en");
    await userEvent.type(await screen.findByLabelText(en["common.email"]), "not-an-email");
    await userEvent.type(screen.getByLabelText(en["common.password"]), "x");
    await userEvent.click(screen.getByRole("button", { name: en["login.submit"] }));
    expect(await screen.findByText(en["error.email"])).toBeInTheDocument();
    expect(calls.some((c) => c.method === "POST")).toBe(false);
  });

  it("signs in and lands in onboarding when the user has no workspace yet", async () => {
    mockApi({
      "GET /api/v1/auth/me/": apiError(401, "not_authenticated"),
      "POST /api/v1/auth/login/": json({ ...USER, email_verified: true }),
      "GET /api/v1/workspaces/": json([]),
    });
    renderApp("/login", "en");
    await userEvent.type(await screen.findByLabelText(en["common.email"]), "sara@example.com");
    await userEvent.type(screen.getByLabelText(en["common.password"]), "Correct-Horse-9");
    await userEvent.click(screen.getByRole("button", { name: en["login.submit"] }));
    expect(await screen.findByRole("heading", { name: en["onboarding.title"] })).toBeInTheDocument();
  });

  it("shows a localised message for wrong credentials, not the raw server text", async () => {
    mockApi({
      ...signedOut,
      "POST /api/v1/auth/login/": apiError(401, "invalid_credentials"),
    });
    renderApp("/login");
    await userEvent.type(await screen.findByLabelText(ar["common.email"]), "a@b.com");
    await userEvent.type(screen.getByLabelText(ar["common.password"]), "whatever");
    await userEvent.click(screen.getByRole("button", { name: ar["login.submit"] }));
    expect(await screen.findByRole("alert")).toHaveTextContent(ar["error.invalidCredentials"]);
  });

  it("shows retry seconds when throttled and a network message when offline", async () => {
    let n = 0;
    mockApi({
      ...signedOut,
      "POST /api/v1/auth/login/": () => {
        n += 1;
        if (n === 1) return apiError(429, "throttled", { retry_after: 42 });
        throw new TypeError("Failed to fetch");
      },
    });
    renderApp("/login", "en");
    await userEvent.type(await screen.findByLabelText(en["common.email"]), "a@b.com");
    await userEvent.type(screen.getByLabelText(en["common.password"]), "x");
    await userEvent.click(screen.getByRole("button", { name: en["login.submit"] }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Try again in 42 seconds");
    await userEvent.click(screen.getByRole("button", { name: en["login.submit"] }));
    await waitFor(() => expect(screen.getByRole("alert")).toHaveTextContent(en["error.network"]));
  });
});

describe("route protection", () => {
  it("redirects an unauthenticated visitor from /app to /login", async () => {
    mockApi(signedOut);
    renderApp("/app");
    expect(await screen.findByRole("heading", { name: ar["login.title"] })).toBeInTheDocument();
  });

  it("logs out and returns to login", async () => {
    let signedIn = true;
    mockApi({
      "GET /api/v1/auth/me/": () => (signedIn ? json({ ...USER, email_verified: true }) : apiError(401, "not_authenticated")),
      "GET /api/v1/workspaces/": json([]),
      "POST /api/v1/auth/logout/": () => {
        signedIn = false;
        return empty();
      },
    });
    renderApp("/onboarding", "en");
    await userEvent.click(await screen.findByRole("button", { name: en["common.logout"] }));
    expect(await screen.findByRole("heading", { name: en["login.title"] })).toBeInTheDocument();
  });
});

describe("register page", () => {
  it("shows server validation messages under the right field", async () => {
    mockApi({
      ...signedOut,
      "POST /api/v1/auth/register/": apiError(400, "validation_error", { password: ["This password is too common."] }),
    });
    renderApp("/register", "en");
    await userEvent.type(await screen.findByLabelText(en["common.name"]), "Sara");
    await userEvent.type(screen.getByLabelText(en["common.email"]), "sara@example.com");
    await userEvent.type(screen.getByLabelText(en["common.password"]), "password1234");
    await userEvent.click(screen.getByRole("button", { name: en["register.submit"] }));
    const msg = await screen.findByText("This password is too common.");
    expect(msg).toHaveAttribute("id");
    expect(screen.getByLabelText(en["common.password"])).toHaveAttribute("aria-invalid", "true");
  });

  it("sends the UI locale and shows the neutral confirmation", async () => {
    const calls = mockApi({ ...signedOut, "POST /api/v1/auth/register/": empty(202) });
    renderApp("/register", "ar");
    await userEvent.type(await screen.findByLabelText(ar["common.name"]), "منى");
    await userEvent.type(screen.getByLabelText(ar["common.email"]), "mona@example.com");
    await userEvent.type(screen.getByLabelText(ar["common.password"]), "Correct-Horse-9");
    await userEvent.click(screen.getByRole("button", { name: ar["register.submit"] }));
    expect(await screen.findByText(ar["register.doneBody"])).toBeInTheDocument();
    expect(calls.find((c) => c.path.endsWith("/register/"))!.body).toMatchObject({ locale: "ar", email: "mona@example.com" });
  });
});

describe("password reset & email verification", () => {
  it("rejects a reset page without uid/token", async () => {
    mockApi(signedOut);
    renderApp("/reset-password");
    expect(await screen.findByText(ar["reset.missingLink"])).toBeInTheDocument();
  });

  it("submits uid+token from the link and shows an invalid-link message", async () => {
    const calls = mockApi({
      ...signedOut,
      "POST /api/v1/auth/password/reset/confirm/": apiError(400, "validation_error", { token: ["Invalid or expired link."] }),
    });
    renderApp("/reset-password?uid=abc&token=def", "en");
    await userEvent.type(await screen.findByLabelText(en["common.password"]), "Brand-New-Pass-42");
    await userEvent.click(screen.getByRole("button", { name: en["reset.submit"] }));
    expect(await screen.findByRole("alert")).toHaveTextContent(en["error.invalidToken"]);
    expect(calls.find((c) => c.path.includes("confirm"))!.body).toEqual({ uid: "abc", token: "def", new_password: "Brand-New-Pass-42" });
  });

  it("verifies the email exactly once from the link", async () => {
    const calls = mockApi({ ...signedOut, "POST /api/v1/auth/email/verify/confirm/": empty() });
    renderApp("/verify-email?uid=abc&token=def", "en");
    expect(await screen.findByText(en["verify.success"])).toBeInTheDocument();
    expect(calls.filter((c) => c.path.includes("verify/confirm"))).toHaveLength(1);
  });

  it("shows the unverified banner on onboarding and can resend", async () => {
    const calls = mockApi({
      "GET /api/v1/auth/me/": json(USER),
      "GET /api/v1/workspaces/": json([]),
      "POST /api/v1/auth/email/verify/request/": empty(),
    });
    renderApp("/onboarding", "en");
    expect(await screen.findByText(en["onboarding.verifyFirst"])).toBeInTheDocument();
    expect(screen.queryByLabelText(en["onboarding.name"])).not.toBeInTheDocument(); // no form until verified
    await userEvent.click(screen.getByRole("button", { name: en["app.resend"] }));
    expect(await screen.findByText(en["app.resent"])).toBeInTheDocument();
    expect(calls.some((c) => c.path.includes("verify/request"))).toBe(true);
  });
});

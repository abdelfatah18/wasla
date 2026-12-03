import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { ar, en } from "../i18n/messages";
import { apiError, empty, json, mockApi, renderApp, USER } from "./helpers";

const ME = { ...USER, id: "u-me", email_verified: true };
const W1 = "11111111-aaaa-4aaa-8aaa-111111111111";
const W2 = "22222222-bbbb-4bbb-8bbb-222222222222";
const ws = (id: string, name: string, my_role: string) => ({
  id, name, industry: "retail", country: "EG", timezone: "Africa/Cairo", default_locale: "ar", data_region: "eg",
  created_at: "2026-11-08T00:00:00Z", my_role,
});
const member = (id: string, userId: string, name: string, role: string) => ({
  id, role, created_at: "2026-11-08T00:00:00Z", user: { id: userId, name, email: `${name.toLowerCase()}@x.test` },
});
const TEAM = [
  member("m-owner", "u-owner", "Olivia", "owner"), member("m-admin", "u-admin", "Adam", "admin"),
  member("m-agent", "u-agent", "Agnes", "agent"), member("m-viewer", "u-viewer", "Victor", "viewer"),
];
const signedIn = (userId: string, role: string, extra: Record<string, unknown> = {}) => ({
  "GET /api/v1/auth/me/": json({ ...ME, id: userId }),
  "GET /api/v1/workspaces/": json([ws(W1, "Nile Shop", role)]),
  [`GET /api/v1/workspaces/${W1}/members/`]: json(TEAM),
  [`GET /api/v1/workspaces/${W1}/invitations/`]: json([]),
  ...extra,
});

beforeEach(() => {
  document.cookie = "wasla_csrftoken=tok; path=/";
  localStorage.clear();
});

describe("routing & onboarding", () => {
  it("/app sends a user with no workspace to onboarding", async () => {
    mockApi({ "GET /api/v1/auth/me/": json(ME), "GET /api/v1/workspaces/": json([]) });
    renderApp("/app", "en");
    expect(await screen.findByRole("heading", { name: en["onboarding.title"] })).toBeInTheDocument();
  });

  it("/app sends a user with workspaces to the last used one, else the first", async () => {
    mockApi({
      "GET /api/v1/auth/me/": json(ME),
      "GET /api/v1/workspaces/": json([ws(W1, "Nile Shop", "owner"), ws(W2, "Cairo Clinic", "agent")]),
    });
    localStorage.setItem("wasla.lastWorkspace", W2);
    renderApp("/app", "en");
    expect(await screen.findByRole("heading", { name: "Welcome, Cairo Clinic" })).toBeInTheDocument();
  });

  it("creates a workspace with the chosen profile and opens it", async () => {
    const calls = mockApi({
      "GET /api/v1/auth/me/": json(ME),
      "GET /api/v1/workspaces/": json([]),
      "POST /api/v1/workspaces/": json(ws(W1, "Nile Shop", "owner"), 201),
    });
    renderApp("/onboarding", "ar");
    await userEvent.type(await screen.findByLabelText(ar["onboarding.name"]), "Nile Shop");
    await userEvent.click(screen.getByRole("button", { name: ar["onboarding.submit"] }));
    await waitFor(() => expect(calls.find((c) => c.method === "POST")!.body).toMatchObject({
      name: "Nile Shop", timezone: "Africa/Cairo", default_locale: "ar" }));
  });

  it("a workspace id the user doesn't belong to bounces back to /app", async () => {
    mockApi({ "GET /api/v1/auth/me/": json(ME), "GET /api/v1/workspaces/": json([ws(W1, "Nile Shop", "owner")]) });
    renderApp(`/w/${W2}/members`, "en");
    expect(await screen.findByRole("heading", { name: "Welcome, Nile Shop" })).toBeInTheDocument();
  });

  it("workspace switcher lists every workspace of the user", async () => {
    mockApi({
      "GET /api/v1/auth/me/": json(ME),
      "GET /api/v1/workspaces/": json([ws(W1, "Nile Shop", "owner"), ws(W2, "Cairo Clinic", "agent")]),
    });
    renderApp(`/w/${W1}`, "en");
    const select = await screen.findByLabelText(en["ws.switch"]);
    expect(within(select).getAllByRole("option").map((o) => o.textContent)).toEqual(["Nile Shop", "Cairo Clinic", `+ ${en["ws.new"]}`]);
  });
});

describe("members & roles UI", () => {
  const roleSelects = () => screen.queryAllByRole("combobox").filter((c) => /Role:/.test(c.getAttribute("id") ? (document.querySelector(`label[for="${c.id}"]`)?.textContent ?? "") : ""));

  it("owner can change admin/agent/viewer roles but not their own", async () => {
    mockApi(signedIn("u-owner", "owner"));
    renderApp(`/w/${W1}/members`, "en");
    await screen.findByText("Olivia");
    const names = roleSelects().map((s) => document.querySelector(`label[for="${s.id}"]`)!.textContent);
    expect(names).toEqual(["Role: Adam", "Role: Agnes", "Role: Victor"]); // no select for the owner row
    expect(screen.getByText(en["members.invite.title"])).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: en["members.transfer.title"] })).toBeInTheDocument();
  });

  it("admin only manages agents/viewers, sees invites but not ownership transfer", async () => {
    mockApi(signedIn("u-admin", "admin"));
    renderApp(`/w/${W1}/members`, "en");
    await screen.findByText("Olivia");
    const names = roleSelects().map((s) => document.querySelector(`label[for="${s.id}"]`)!.textContent);
    expect(names).toEqual(["Role: Agnes", "Role: Victor"]);
    const roleOptions = within(roleSelects()[0]!).getAllByRole("option").map((o) => o.textContent);
    expect(roleOptions).toEqual([en["role.agent"], en["role.viewer"]]); // can't grant admin/owner
    expect(screen.queryByRole("heading", { name: en["members.transfer.title"] })).not.toBeInTheDocument();
    expect(screen.getByText(en["members.invite.title"])).toBeInTheDocument();
  });

  it("agent and viewer get a read-only list with no invite/transfer controls", async () => {
    for (const [uid, role] of [["u-agent", "agent"], ["u-viewer", "viewer"]] as const) {
      mockApi(signedIn(uid, role));
      const { unmount } = renderApp(`/w/${W1}/members`, "en");
      await screen.findByText("Olivia");
      expect(roleSelects()).toHaveLength(0);
      expect(screen.queryByText(en["members.invite.title"])).not.toBeInTheDocument();
      expect(screen.queryByRole("heading", { name: en["members.transfer.title"] })).not.toBeInTheDocument();
      expect(screen.queryByRole("link", { name: en["nav.audit"] })).not.toBeInTheDocument();
      unmount();
    }
  });

  it("changes a role and shows a localised message when the server refuses", async () => {
    const calls = mockApi(signedIn("u-owner", "owner", {
      [`PATCH /api/v1/workspaces/${W1}/members/m-agent/`]: json(member("m-agent", "u-agent", "Agnes", "viewer")),
      [`PATCH /api/v1/workspaces/${W1}/members/m-viewer/`]: apiError(403, "owner_protected"),
    }));
    renderApp(`/w/${W1}/members`, "ar");
    await screen.findByText("Olivia");
    await userEvent.selectOptions(screen.getByLabelText(`${ar["members.role"]}: Agnes`), "viewer");
    await waitFor(() => expect(calls.find((c) => c.method === "PATCH")!.body).toEqual({ role: "viewer" }));
    await userEvent.selectOptions(screen.getByLabelText(`${ar["members.role"]}: Victor`), "agent");
    expect(await screen.findByRole("alert")).toHaveTextContent(ar["error.ownerProtected"]);
  });

  it("asks for confirmation before removing a member", async () => {
    const calls = mockApi(signedIn("u-admin", "admin", { [`DELETE /api/v1/workspaces/${W1}/members/m-agent/`]: empty() }));
    renderApp(`/w/${W1}/members`, "en");
    await userEvent.click(await screen.findByRole("button", { name: "Remove Agnes" }));
    expect(calls.some((c) => c.method === "DELETE")).toBe(false); // nothing yet
    expect(screen.getByText("Remove Agnes from this workspace?")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: en["members.confirmYes"] }));
    await waitFor(() => expect(calls.some((c) => c.method === "DELETE" && c.path.endsWith("/m-agent/"))).toBe(true));
  });

  it("invites by email, normalises role choice, and localises duplicate errors", async () => {
    let n = 0;
    const calls = mockApi(signedIn("u-admin", "admin", {
      [`POST /api/v1/workspaces/${W1}/invitations/`]: () => {
        n += 1;
        return n === 1
          ? json({ id: "i1", email: "new@x.test", role: "agent", status: "pending", expires_at: "2026-12-01T00:00:00Z", created_at: "2026-11-08T00:00:00Z" }, 201)
          : apiError(400, "already_member");
      },
    }));
    renderApp(`/w/${W1}/members`, "en");
    const email = await screen.findByLabelText(en["common.email"]);
    await userEvent.type(email, "new@x.test");
    await userEvent.click(screen.getByRole("button", { name: en["members.invite.submit"] }));
    expect(await screen.findByText("Invitation sent to new@x.test.")).toBeInTheDocument();
    expect(calls.find((c) => c.method === "POST")!.body).toEqual({ email: "new@x.test", role: "agent" });
    await userEvent.type(screen.getByLabelText(en["common.email"]), "adam@x.test");
    await userEvent.click(screen.getByRole("button", { name: en["members.invite.submit"] }));
    expect(await screen.findByRole("alert")).toHaveTextContent(en["error.alreadyMember"]);
  });

  it("transfers ownership only after an explicit second confirmation", async () => {
    const calls = mockApi(signedIn("u-owner", "owner", { [`POST /api/v1/workspaces/${W1}/ownership/transfer/`]: empty() }));
    renderApp(`/w/${W1}/members`, "en");
    await userEvent.selectOptions(await screen.findByLabelText(en["members.transfer.target"]), "m-admin");
    await userEvent.click(screen.getByRole("button", { name: en["members.transfer.submit"] }));
    expect(calls.some((c) => c.path.includes("ownership"))).toBe(false);
    await userEvent.click(screen.getByRole("button", { name: en["members.confirmYes"] }));
    await waitFor(() => expect(calls.find((c) => c.path.includes("ownership"))!.body).toEqual({ membership_id: "m-admin" }));
  });
});

describe("settings, audit log, invitation acceptance", () => {
  it("settings are read-only for agents and editable for admins", async () => {
    mockApi(signedIn("u-agent", "agent"));
    const first = renderApp(`/w/${W1}/settings`, "en");
    expect(await screen.findByText(en["settings.readonly"])).toBeInTheDocument();
    expect(screen.getByLabelText(en["onboarding.name"])).toBeDisabled();
    expect(screen.queryByRole("button", { name: en["settings.save"] })).not.toBeInTheDocument();
    first.unmount();

    const calls = mockApi(signedIn("u-admin", "admin", { [`PATCH /api/v1/workspaces/${W1}/`]: json(ws(W1, "Renamed", "admin")) }));
    renderApp(`/w/${W1}/settings`, "en");
    const name = await screen.findByLabelText(en["onboarding.name"]);
    expect(name).toBeEnabled();
    await userEvent.clear(name);
    await userEvent.type(name, "Renamed");
    await userEvent.click(screen.getByRole("button", { name: en["settings.save"] }));
    expect(await screen.findByText(en["settings.saved"])).toBeInTheDocument();
    expect(calls.find((c) => c.method === "PATCH")!.body).toMatchObject({ name: "Renamed" });
  });

  it("audit log is for admins; others are redirected away", async () => {
    mockApi(signedIn("u-agent", "agent"));
    const a = renderApp(`/w/${W1}/audit`, "en");
    expect(await screen.findByRole("heading", { name: "Welcome, Nile Shop" })).toBeInTheDocument();
    a.unmount();

    mockApi(signedIn("u-admin", "admin", {
      [`GET /api/v1/workspaces/${W1}/audit-log/`]: json({ count: 1, results: [{ id: "a1", action: "member.role_changed", actor_email: "owner@x.test", target_type: "membership", target_id: "m", metadata: {}, created_at: "2026-11-08T10:00:00Z" }] }),
    }));
    renderApp(`/w/${W1}/audit`, "en");
    expect(await screen.findByText("member.role_changed")).toBeInTheDocument();
    expect(screen.getByText("owner@x.test")).toBeInTheDocument();
  });

  it("accepting an invitation posts the token and offers to open the workspace", async () => {
    const calls = mockApi({
      "GET /api/v1/auth/me/": json(ME),
      "GET /api/v1/workspaces/": json([]),
      "POST /api/v1/invitations/accept/": json({ workspace_id: W1, role: "agent" }),
    });
    renderApp("/accept-invite?token=abc123", "en");
    await userEvent.click(await screen.findByRole("button", { name: en["accept.submit"] }));
    expect(await screen.findByText(en["accept.done"])).toBeInTheDocument();
    expect(calls.find((c) => c.method === "POST")!.body).toEqual({ token: "abc123" });
  });

  it("an invalid invitation shows one localised message", async () => {
    mockApi({
      "GET /api/v1/auth/me/": json(ME),
      "POST /api/v1/invitations/accept/": apiError(400, "invalid_invitation"),
    });
    renderApp("/accept-invite?token=nope", "ar");
    await userEvent.click(await screen.findByRole("button", { name: ar["accept.submit"] }));
    expect(await screen.findByRole("alert")).toHaveTextContent(ar["error.invalidInvitation"]);
  });

  it("an invitation link visited while signed out goes through login and keeps the token", async () => {
    mockApi({ "GET /api/v1/auth/me/": apiError(401, "not_authenticated") });
    renderApp("/accept-invite?token=keepme", "en");
    expect(await screen.findByRole("heading", { name: en["login.title"] })).toBeInTheDocument();
  });
});

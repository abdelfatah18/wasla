import { api } from "../api/client";
import { setLocaleForTest } from "./locale-util";
import { apiError, empty, json, mockApi } from "./helpers";

describe("api client", () => {
  beforeEach(() => {
    document.cookie = "wasla_csrftoken=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
    setLocaleForTest("ar");
  });

  it("sends Accept-Language and no CSRF header on GET", async () => {
    const calls = mockApi({ "GET /api/v1/auth/me/": apiError(401, "not_authenticated") });
    await api.GET("/api/v1/auth/me/");
    expect(calls).toHaveLength(1);
    expect(calls[0]!.headers.get("Accept-Language")).toBe("ar");
    expect(calls[0]!.headers.get("X-CSRFToken")).toBeNull();
  });

  it("fetches a CSRF cookie first when missing, then sends it on POST", async () => {
    const calls = mockApi({
      "GET /api/v1/auth/csrf/": () => {
        document.cookie = "wasla_csrftoken=tok123; path=/";
        return json({ csrf_token: "tok123" });
      },
      "POST /api/v1/auth/logout/": empty(),
    });
    await api.POST("/api/v1/auth/logout/");
    expect(calls.map((c) => `${c.method} ${c.path}`)).toEqual(["GET /api/v1/auth/csrf/", "POST /api/v1/auth/logout/"]);
    expect(calls[1]!.headers.get("X-CSRFToken")).toBe("tok123");
  });

  it("reuses an existing CSRF cookie without an extra request", async () => {
    document.cookie = "wasla_csrftoken=abc; path=/";
    const calls = mockApi({ "POST /api/v1/auth/logout/": empty() });
    await api.POST("/api/v1/auth/logout/");
    expect(calls).toHaveLength(1);
    expect(calls[0]!.headers.get("X-CSRFToken")).toBe("abc");
  });
});

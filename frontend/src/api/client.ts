import createClient, { type Middleware } from "openapi-fetch";

import { getCurrentLocale } from "../i18n/locale";
import type { components, paths } from "./schema";

export type User = components["schemas"]["User"];
export type ErrorBody = components["schemas"]["ErrorBody"];

const CSRF_COOKIE = "wasla_csrftoken";
const SAFE = new Set(["GET", "HEAD", "OPTIONS"]);

export function readCookie(name: string): string | null {
  const match = document.cookie.split("; ").find((c) => c.startsWith(`${name}=`));
  return match ? decodeURIComponent(match.slice(name.length + 1)) : null;
}

async function ensureCsrfCookie(): Promise<string> {
  const existing = readCookie(CSRF_COOKIE);
  if (existing) return existing;
  const res = await fetch(new URL("/api/v1/auth/csrf/", window.location.origin), { credentials: "include" });
  const body = (await res.json()) as { csrf_token: string };
  return readCookie(CSRF_COOKIE) ?? body.csrf_token;
}

const middleware: Middleware = {
  async onRequest({ request }) {
    request.headers.set("Accept-Language", getCurrentLocale());
    if (!SAFE.has(request.method)) {
      request.headers.set("X-CSRFToken", await ensureCsrfCookie());
    }
    return request;
  },
};

export const api = createClient<paths>({
  baseUrl: typeof window === "undefined" ? "http://localhost" : window.location.origin,
  credentials: "include",
  // resolved lazily so tests (and polyfills) can replace global fetch
  fetch: (request) => globalThis.fetch(request),
});
api.use(middleware);

/** Normalised API failure: carries the backend error envelope fields. */
export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public details: Record<string, unknown> = {},
  ) {
    super(message);
  }
}

export function toApiError(error: unknown, status: number): ApiError {
  const body = (error as { error?: ErrorBody } | undefined)?.error;
  if (body) return new ApiError(status, body.code, body.message, body.details);
  return new ApiError(status, "error", "Request failed");
}

/** Run a request, throwing ApiError on any failure (including network errors). */
export async function call<T>(
  run: () => Promise<{ data?: T; error?: unknown; response: Response }>,
): Promise<T | undefined> {
  let result;
  try {
    result = await run();
  } catch {
    throw new ApiError(0, "network_error", "Network error");
  }
  if (result.error !== undefined || !result.response.ok) {
    throw toApiError(result.error, result.response.status);
  }
  return result.data;
}

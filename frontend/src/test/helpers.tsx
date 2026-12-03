import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import type { ReactNode } from "react";
import { MemoryRouter } from "react-router-dom";
import { vi } from "vitest";

import { LocaleProvider, type Locale } from "../i18n/locale";
import { AppRoutes } from "../routes";

type Handler = (req: { method: string; path: string; body: unknown; headers: Headers }) => Response;
export type Calls = { method: string; path: string; body: unknown; headers: Headers }[];

export const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
export const empty = (status = 204) => new Response(null, { status });
export const apiError = (status: number, code: string, details: Record<string, unknown> = {}) =>
  json({ error: { code, message: code, details, request_id: "rid" } }, status);

/** Route table keyed by "METHOD /path". Unknown routes fail the test loudly. */
export function mockApi(routes: Record<string, Handler | Response>) {
  const calls: Calls = [];
  const fn = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const request = input instanceof Request ? input : new Request(String(input), init);
    const path = new URL(request.url).pathname;
    const method = request.method;
    let body: unknown;
    const text = await request.clone().text();
    if (text) body = JSON.parse(text);
    const call = { method, path, body, headers: request.headers };
    calls.push(call);
    const route = routes[`${method} ${path}`];
    if (!route) throw new Error(`Unmocked API call: ${method} ${path}`);
    return typeof route === "function" ? route(call) : route.clone();
  });
  vi.stubGlobal("fetch", fn);
  return calls;
}

export function renderApp(path: string, locale: Locale = "ar", ui?: ReactNode) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <LocaleProvider initial={locale}>
        <MemoryRouter initialEntries={[path]}>{ui ?? <AppRoutes />}</MemoryRouter>
      </LocaleProvider>
    </QueryClientProvider>,
  );
}

export const USER = {
  id: "11111111-1111-1111-1111-111111111111",
  email: "sara@example.com",
  name: "سارة",
  locale: "ar",
  email_verified: false,
  created_at: "2026-11-08T00:00:00Z",
};

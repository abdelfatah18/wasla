import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, resolve } from "node:path";

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? files(p) : p.endsWith(".tsx") ? [p] : [];
  });
}

// Design-system rule: logical properties only (ms-/me-/ps-/pe-/start-/end-/text-start...), never physical left/right.
const FORBIDDEN = /(?:^|[\s"'`:])-?(?:m[lr]|p[lr]|left|right|border-[lr]|rounded-[lr]|rounded-t[lr]|rounded-b[lr]|text-left|text-right|float-left|float-right)(?:-[\w./[\]]+)?(?=[\s"'`])/;

describe("RTL: no physical direction utilities in components", () => {
  const all = files(resolve(__dirname, ".."));
  it("finds source files to scan", () => expect(all.length).toBeGreaterThan(10));
  it.each(all.map((f) => [f.replace(resolve(__dirname, "..") + "/", ""), f]))("%s", (_name, file) => {
    const src = readFileSync(file as string, "utf8");
    const hit = src.split("\n").findIndex((line) => /className/.test(line) && FORBIDDEN.test(line));
    expect(hit, `physical direction class on line ${hit + 1}`).toBe(-1);
  });
});

import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const css = readFileSync(resolve(__dirname, "../index.css"), "utf8");
const token = (name: string) => {
  const m = css.match(new RegExp(`--color-${name}:\\s*(#[0-9a-fA-F]{6})`));
  if (!m) throw new Error(`token ${name} not found`);
  return m[1]!;
};
const lum = (hex: string) => {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((c) =>
    c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4,
  ) as [number, number, number];
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const ratio = (a: string, b: string) => {
  const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x) as [number, number];
  return (hi + 0.05) / (lo + 0.05);
};

// [foreground token, background token, minimum ratio]. 4.5 = WCAG AA normal text, 3 = non-text/large UI.
const TEXT: [string, string][] = [
  ["ink", "surface"], ["ink", "canvas"], ["muted", "surface"], ["muted", "canvas"],
  ["surface", "brand-600"], ["surface", "brand-700"], ["brand-700", "brand-50"], ["brand-700", "surface"],
  ["surface", "navy-900"], ["surface", "accent-700"], ["accent-700", "accent-50"],
  ["danger-700", "danger-50"], ["danger-700", "surface"], ["success-700", "success-50"],
  ["warning-700", "warning-50"], ["info-700", "info-50"], ["navy-900", "surface"],
];

describe("design tokens meet WCAG 2.1 AA", () => {
  it.each(TEXT)("text %s on %s >= 4.5:1", (fg, bg) => {
    expect(ratio(token(fg), token(bg))).toBeGreaterThanOrEqual(4.5);
  });
  it("input borders (non-text UI) >= 3:1 on surface", () => {
    expect(ratio(token("line"), token("surface"))).toBeGreaterThanOrEqual(3);
  });
  it("focus ring colour >= 3:1 on surface and canvas", () => {
    expect(ratio(token("brand-600"), token("surface"))).toBeGreaterThanOrEqual(3);
    expect(ratio(token("brand-600"), token("canvas"))).toBeGreaterThanOrEqual(3);
  });
});

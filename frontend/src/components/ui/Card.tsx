import type { ReactNode } from "react";

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-card border border-line/40 bg-surface p-6 shadow-sm ${className}`}>{children}</div>;
}

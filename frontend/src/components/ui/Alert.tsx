import type { ReactNode } from "react";

type Variant = "danger" | "success" | "warning" | "info";

const styles: Record<Variant, string> = {
  danger: "bg-danger-50 text-danger-700 border-danger-700",
  success: "bg-success-50 text-success-700 border-success-700",
  warning: "bg-warning-50 text-warning-700 border-warning-700",
  info: "bg-info-50 text-info-700 border-info-700",
};

// Status is never conveyed by colour alone: every variant has a text label via `title` or its message.
export function Alert({ variant = "info", title, children }: { variant?: Variant; title?: string; children: ReactNode }) {
  return (
    <div
      role={variant === "danger" ? "alert" : "status"}
      className={`rounded-lg border-s-4 p-3 text-sm ${styles[variant]}`}
    >
      {title && <p className="font-semibold">{title}</p>}
      <div>{children}</div>
    </div>
  );
}

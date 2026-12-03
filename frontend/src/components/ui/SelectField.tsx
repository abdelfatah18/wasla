import { useId, type Ref, type SelectHTMLAttributes } from "react";

export interface SelectFieldProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label: string;
  error?: string;
  hideLabel?: boolean;
  ref?: Ref<HTMLSelectElement>;
}

export function SelectField({ label, error, hideLabel, id, className = "", ref, children, ...rest }: SelectFieldProps) {
  const auto = useId();
  const selectId = id ?? auto;
  return (
    <div className="space-y-1.5">
      <label htmlFor={selectId} className={hideLabel ? "sr-only" : "block text-sm font-medium text-ink"}>
        {label}
      </label>
      <select
        {...rest}
        ref={ref}
        id={selectId}
        aria-invalid={error ? true : undefined}
        className={`block min-h-11 w-full rounded-lg border bg-surface px-3 text-base text-ink ${
          error ? "border-danger-700" : "border-line"
        } ${className}`}
      >
        {children}
      </select>
      {error && <p className="text-sm font-medium text-danger-700">{error}</p>}
    </div>
  );
}

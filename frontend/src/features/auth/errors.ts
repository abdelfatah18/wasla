import type { IntlShape } from "react-intl";
import type { FieldValues, Path, UseFormSetError } from "react-hook-form";

import { ApiError } from "../../api/client";

/** Localised, user-safe text for any API failure. Never shows raw server internals. */
export function errorMessage(intl: IntlShape, e: unknown): string {
  if (!(e instanceof ApiError)) return intl.formatMessage({ id: "error.generic" });
  switch (e.code) {
    case "network_error":
      return intl.formatMessage({ id: "error.network" });
    case "invalid_credentials":
      return intl.formatMessage({ id: "error.invalidCredentials" });
    case "csrf_failed":
      return intl.formatMessage({ id: "error.csrf" });
    case "email_not_verified":
      return intl.formatMessage({ id: "error.emailNotVerified" });
    case "permission_denied":
      return intl.formatMessage({ id: "error.permissionDenied" });
    case "not_found":
      return intl.formatMessage({ id: "error.notFound" });
    case "owner_protected":
      return intl.formatMessage({ id: "error.ownerProtected" });
    case "cannot_change_own_role":
      return intl.formatMessage({ id: "error.ownOwnRole" });
    case "invalid_transfer_target":
      return intl.formatMessage({ id: "error.invalidTransfer" });
    case "already_member":
      return intl.formatMessage({ id: "error.alreadyMember" });
    case "invitation_exists":
      return intl.formatMessage({ id: "error.invitationExists" });
    case "invitation_limit":
      return intl.formatMessage({ id: "error.invitationLimit" });
    case "invitation_not_pending":
      return intl.formatMessage({ id: "error.invitationNotPending" });
    case "invalid_invitation":
      return intl.formatMessage({ id: "error.invalidInvitation" });
    case "throttled":
      return intl.formatMessage(
        { id: "error.throttled" },
        { seconds: Math.ceil(Number(e.details.retry_after ?? 60)) },
      );
    default:
      return intl.formatMessage({ id: "error.generic" });
  }
}

/**
 * Map a 400 validation_error onto form fields. Server messages are localised by the backend
 * (Accept-Language). Returns messages that don't belong to a known field.
 */
export function applyServerErrors<T extends FieldValues>(
  e: unknown,
  setError: UseFormSetError<T>,
  fields: readonly string[],
): string[] {
  if (!(e instanceof ApiError) || e.code !== "validation_error") return [];
  const leftovers: string[] = [];
  for (const [key, value] of Object.entries(e.details)) {
    const msgs = (Array.isArray(value) ? value : [value]).map(String);
    if (fields.includes(key)) setError(key as Path<T>, { type: "server", message: msgs.join(" ") });
    else leftovers.push(...msgs);
  }
  return leftovers;
}

export function isInvalidToken(e: unknown): boolean {
  return e instanceof ApiError && e.code === "validation_error" && "token" in e.details;
}

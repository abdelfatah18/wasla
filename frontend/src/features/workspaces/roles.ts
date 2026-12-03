export type Role = "owner" | "admin" | "agent" | "viewer";
export type Assignable = Exclude<Role, "owner">;

// Mirrors backend apps/workspaces/permissions.py (the server is the authority; this only shapes the UI).
const MANAGEABLE: Record<string, Assignable[]> = {
  owner: ["admin", "agent", "viewer"],
  admin: ["agent", "viewer"],
};

export const assignableBy = (role: string | null | undefined): Assignable[] => MANAGEABLE[role ?? ""] ?? [];
export const canManage = (actor: string | null | undefined, target: string): boolean =>
  assignableBy(actor).includes(target as Assignable);
export const isAdmin = (role: string | null | undefined): boolean => role === "owner" || role === "admin";

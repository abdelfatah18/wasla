import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, call } from "../../api/client";
import type { components } from "../../api/schema";

export type Workspace = components["schemas"]["Workspace"];
export type Member = components["schemas"]["Member"];
export type Invitation = components["schemas"]["Invitation"];
export type AuditEntry = components["schemas"]["AuditEntry"];
type Assignable = components["schemas"]["AssignableRoleEnum"];

const k = {
  list: ["workspaces"] as const,
  one: (id: string) => ["workspaces", id] as const,
  members: (id: string) => ["workspaces", id, "members"] as const,
  invitations: (id: string) => ["workspaces", id, "invitations"] as const,
  audit: (id: string, offset: number) => ["workspaces", id, "audit", offset] as const,
};

export function useWorkspaces() {
  return useQuery({
    queryKey: k.list,
    queryFn: async () => (await call(() => api.GET("/api/v1/workspaces/"))) ?? [],
  });
}

export function useCreateWorkspace() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (body: { name: string; industry?: string; timezone?: string; default_locale?: "ar" | "en" }) =>
      call(() => api.POST("/api/v1/workspaces/", { body })),
    onSuccess: () => qc.invalidateQueries({ queryKey: k.list }),
  });
}

export function useUpdateWorkspace(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (body: { name?: string; industry?: string; timezone?: string; default_locale?: "ar" | "en" }) =>
      call(() => api.PATCH("/api/v1/workspaces/{workspace_id}/", { params: { path: { workspace_id: id } }, body })),
    onSuccess: () => qc.invalidateQueries({ queryKey: k.list }),
  });
}

export function useMembers(id: string) {
  return useQuery({
    queryKey: k.members(id),
    queryFn: async () =>
      (await call(() => api.GET("/api/v1/workspaces/{workspace_id}/members/", { params: { path: { workspace_id: id } } }))) ?? [],
  });
}

export function useChangeRole(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (v: { memberId: string; role: Assignable }) =>
      call(() =>
        api.PATCH("/api/v1/workspaces/{workspace_id}/members/{member_id}/", {
          params: { path: { workspace_id: id, member_id: v.memberId } },
          body: { role: v.role },
        }),
      ),
    onSettled: () => qc.invalidateQueries({ queryKey: k.members(id) }),
  });
}

export function useRemoveMember(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (memberId: string) =>
      call(() =>
        api.DELETE("/api/v1/workspaces/{workspace_id}/members/{member_id}/", {
          params: { path: { workspace_id: id, member_id: memberId } },
        }),
      ),
    onSettled: () => qc.invalidateQueries({ queryKey: ["workspaces"] }),
  });
}

export function useTransferOwnership(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (membershipId: string) =>
      call(() =>
        api.POST("/api/v1/workspaces/{workspace_id}/ownership/transfer/", {
          params: { path: { workspace_id: id } },
          body: { membership_id: membershipId },
        }),
      ),
    onSettled: () => qc.invalidateQueries({ queryKey: ["workspaces"] }),
  });
}

export function useInvitations(id: string, enabled: boolean) {
  return useQuery({
    queryKey: k.invitations(id),
    enabled,
    queryFn: async () =>
      (await call(() => api.GET("/api/v1/workspaces/{workspace_id}/invitations/", { params: { path: { workspace_id: id } } }))) ?? [],
  });
}

export function useInvite(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (body: { email: string; role: Assignable }) =>
      call(() => api.POST("/api/v1/workspaces/{workspace_id}/invitations/", { params: { path: { workspace_id: id } }, body })),
    onSuccess: () => qc.invalidateQueries({ queryKey: k.invitations(id) }),
  });
}

export function useRevokeInvitation(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (invitationId: string) =>
      call(() =>
        api.DELETE("/api/v1/workspaces/{workspace_id}/invitations/{invitation_id}/", {
          params: { path: { workspace_id: id, invitation_id: invitationId } },
        }),
      ),
    onSettled: () => qc.invalidateQueries({ queryKey: k.invitations(id) }),
  });
}

export function useAcceptInvitation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (token: string) => call(() => api.POST("/api/v1/invitations/accept/", { body: { token } })),
    onSuccess: () => qc.invalidateQueries({ queryKey: k.list }),
  });
}

export function useAuditLog(id: string, offset: number, enabled: boolean) {
  return useQuery({
    queryKey: k.audit(id, offset),
    enabled,
    queryFn: async () =>
      call(() =>
        api.GET("/api/v1/workspaces/{workspace_id}/audit-log/", {
          params: { path: { workspace_id: id }, query: { limit: 50, offset } },
        }),
      ),
  });
}

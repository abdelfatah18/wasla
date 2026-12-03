import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, ApiError, call, type User } from "../../api/client";

export const ME_KEY = ["me"] as const;

/** Current user, or null when signed out (401 is not an error here). */
export function useMe() {
  return useQuery<User | null>({
    queryKey: ME_KEY,
    retry: false,
    staleTime: 60_000,
    queryFn: async () => {
      try {
        return (await call(() => api.GET("/api/v1/auth/me/"))) ?? null;
      } catch (e) {
        if (e instanceof ApiError && e.status === 401) return null;
        throw e;
      }
    },
  });
}

export function useLogin() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (body: { email: string; password: string }) =>
      call(() => api.POST("/api/v1/auth/login/", { body })),
    onSuccess: (user) => qc.setQueryData(ME_KEY, user ?? null),
  });
}

export function useLogout() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async () => call(() => api.POST("/api/v1/auth/logout/")),
    onSuccess: () => qc.clear(),
  });
}

export function useRegister() {
  return useMutation({
    mutationFn: async (body: { email: string; name: string; password: string; locale: "ar" | "en" }) =>
      call(() => api.POST("/api/v1/auth/register/", { body })),
  });
}

export function useRequestReset() {
  return useMutation({
    mutationFn: async (body: { email: string }) => call(() => api.POST("/api/v1/auth/password/reset/", { body })),
  });
}

export function useConfirmReset() {
  return useMutation({
    mutationFn: async (body: { uid: string; token: string; new_password: string }) =>
      call(() => api.POST("/api/v1/auth/password/reset/confirm/", { body })),
  });
}

export function useVerifyEmail() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (body: { uid: string; token: string }) =>
      call(() => api.POST("/api/v1/auth/email/verify/confirm/", { body })),
    onSuccess: () => qc.invalidateQueries({ queryKey: ME_KEY }),
  });
}

export function useResendVerification() {
  return useMutation({
    mutationFn: async () => call(() => api.POST("/api/v1/auth/email/verify/request/")),
  });
}

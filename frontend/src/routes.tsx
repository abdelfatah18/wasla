import { lazy, Suspense, type ReactElement } from "react";
import { Navigate, Route, Routes } from "react-router-dom";

import { Spinner } from "./components/ui/Button";
import { NotFoundPage } from "./features/app/NotFoundPage";
import { ForgotPasswordPage } from "./features/auth/ForgotPasswordPage";
import { LoginPage } from "./features/auth/LoginPage";
import { RegisterPage } from "./features/auth/RegisterPage";
import { RequireAuth } from "./features/auth/RequireAuth";
import { ResetPasswordPage } from "./features/auth/ResetPasswordPage";
import { VerifyEmailPage } from "./features/auth/VerifyEmailPage";
import { AppHome } from "./features/workspaces/AppHome";
import { OnboardingPage } from "./features/workspaces/OnboardingPage";
import { WorkspaceLayout } from "./features/workspaces/WorkspaceLayout";

// Workspace pages are split into their own chunks: the login/register bundle stays small and fast.
const OverviewPage = lazy(() => import("./features/workspaces/OverviewPage"));
const MembersPage = lazy(() => import("./features/workspaces/MembersPage"));
const SettingsPage = lazy(() => import("./features/workspaces/SettingsPage"));
const AuditPage = lazy(() => import("./features/workspaces/AuditPage"));
const AcceptInvitePage = lazy(() => import("./features/workspaces/AcceptInvitePage"));

const guarded = (el: ReactElement) => (
  <RequireAuth>
    <Suspense fallback={<Spinner label="…" />}>{el}</Suspense>
  </RequireAuth>
);

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/app" replace />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />
      <Route path="/verify-email" element={<VerifyEmailPage />} />
      <Route path="/app" element={guarded(<AppHome />)} />
      <Route path="/onboarding" element={guarded(<OnboardingPage />)} />
      <Route path="/accept-invite" element={guarded(<AcceptInvitePage />)} />
      <Route path="/w/:workspaceId" element={guarded(<WorkspaceLayout />)}>
        <Route index element={<Suspense fallback={null}><OverviewPage /></Suspense>} />
        <Route path="members" element={<Suspense fallback={null}><MembersPage /></Suspense>} />
        <Route path="settings" element={<Suspense fallback={null}><SettingsPage /></Suspense>} />
        <Route path="audit" element={<Suspense fallback={null}><AuditPage /></Suspense>} />
      </Route>
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

from rest_framework import exceptions
from rest_framework.authentication import SessionAuthentication


class SessionAuthentication401(SessionAuthentication):
    """Session auth that answers 401 (not 403) when unauthenticated, per docs/API_CONTRACTS.md,
    and reports CSRF problems with a dedicated error code."""

    def authenticate_header(self, request):
        return "Session"

    def enforce_csrf(self, request):
        try:
            super().enforce_csrf(request)
        except exceptions.PermissionDenied as exc:
            raise exceptions.PermissionDenied("CSRF verification failed.", code="csrf_failed") from exc

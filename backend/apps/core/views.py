import logging

from django.core.cache import cache
from django.db import connection
from django.http import HttpResponseNotFound, JsonResponse
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)


def check_database() -> bool:
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
        return True
    except Exception:  # noqa: BLE001
        logger.exception("health: database check failed")
        return False


def check_cache() -> bool:
    try:
        cache.set("health:ping", "1", 5)
        return cache.get("health:ping") == "1"
    except Exception:  # noqa: BLE001
        logger.exception("health: cache check failed")
        return False


class HealthView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(responses={200: dict, 503: dict}, auth=[])
    def get(self, request):
        checks = {"database": check_database(), "cache": check_cache()}
        ok = all(checks.values())
        body = {
            "status": "ok" if ok else "degraded",
            "checks": {k: "ok" if v else "fail" for k, v in checks.items()},
        }
        return Response(body, status=200 if ok else 503)


def _json_error(request, code, message, status):
    return JsonResponse(
        {
            "error": {
                "code": code,
                "message": message,
                "details": {},
                "request_id": getattr(request, "request_id", None),
            }
        },
        status=status,
    )


def csrf_failure(request, reason=""):
    return _json_error(request, "csrf_failed", "CSRF verification failed.", 403)


def not_found(request, exception=None):
    if request.path.startswith("/api/"):
        return _json_error(request, "not_found", "Not found.", 404)
    return HttpResponseNotFound("Not found")


def server_error(request):
    return _json_error(request, "server_error", "Internal server error.", 500)

"""Uniform error envelope: {"error": {"code", "message", "details", "request_id"}}."""
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler


def build_error(code, message, status, request=None, details=None):
    return Response(
        {
            "error": {
                "code": code,
                "message": message,
                "details": details or {},
                "request_id": getattr(request, "request_id", None),
            }
        },
        status=status,
    )


def _with_headers(new, old):
    """Keep headers DRF set (WWW-Authenticate, Retry-After, Allow)."""
    for key, value in old.items():
        new[key] = value
    return new


def exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return None  # unhandled -> Django handler500 (never leaks internals)
    request = context.get("request")
    if isinstance(exc, exceptions.ValidationError):
        data = response.data
        details = data if isinstance(data, dict) else {"non_field_errors": data}
        return _with_headers(build_error("validation_error", "Invalid input.", 400, request, details), response)
    code = getattr(exc, "get_codes", lambda: "error")()
    if not isinstance(code, str):
        code = "error"
    details = {}
    if isinstance(exc, exceptions.Throttled):
        details = {"retry_after": exc.wait}
        code = "throttled"
    return _with_headers(build_error(code, str(exc.detail), response.status_code, request, details), response)

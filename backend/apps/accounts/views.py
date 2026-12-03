from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework import exceptions, serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.core.serializers import ErrorEnvelopeSerializer

from . import services
from .serializers import (
    EmailVerifyConfirmSerializer,
    LoginSerializer,
    PasswordChangeSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserSerializer,
)

ERR = {400: ErrorEnvelopeSerializer, 401: ErrorEnvelopeSerializer, 403: ErrorEnvelopeSerializer,
       429: ErrorEnvelopeSerializer}
csrf_guard = method_decorator(csrf_protect, name="dispatch")


class PublicPostView(APIView):
    """Unauthenticated POST endpoints: CSRF is enforced explicitly (prevents login-CSRF)."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]


class ThrottledAuthedView(APIView):
    throttle_classes = [ScopedRateThrottle]


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(responses={200: dict}, auth=[])
    def get(self, request):
        return Response({"csrf_token": get_token(request)})


@csrf_guard
class RegisterView(PublicPostView):
    throttle_scope = "auth_register"

    @extend_schema(request=RegisterSerializer, responses={202: None, **ERR}, auth=[])
    def post(self, request):
        s = RegisterSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        services.register_user(**s.validated_data)
        return Response(status=status.HTTP_202_ACCEPTED)


@csrf_guard
class LoginView(PublicPostView):
    throttle_scope = "auth_login"

    @extend_schema(request=LoginSerializer, responses={200: UserSerializer, **ERR}, auth=[])
    def post(self, request):
        s = LoginSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        user = authenticate(request, username=s.validated_data["email"],
                            password=s.validated_data["password"])
        if user is None:
            raise exceptions.AuthenticationFailed("Invalid email or password.", code="invalid_credentials")
        login(request, user)
        return Response(UserSerializer(user).data)


class LogoutView(APIView):
    @extend_schema(request=None, responses={204: None, **ERR})
    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    @extend_schema(responses={200: UserSerializer, **ERR})
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    @extend_schema(request=UserSerializer, responses={200: UserSerializer, **ERR})
    def patch(self, request):
        s = UserSerializer(request.user, data=request.data, partial=True)
        s.is_valid(raise_exception=True)
        s.save()
        return Response(s.data)


class PasswordChangeView(ThrottledAuthedView):
    throttle_scope = "auth_password_change"

    @extend_schema(request=PasswordChangeSerializer, responses={204: None, **ERR})
    def post(self, request):
        s = PasswordChangeSerializer(data=request.data, context={"request": request})
        s.is_valid(raise_exception=True)
        request.user.set_password(s.validated_data["new_password"])
        request.user.save(update_fields=["password", "updated_at"])
        update_session_auth_hash(request, request.user)  # keep this session, drop others
        return Response(status=status.HTTP_204_NO_CONTENT)


@csrf_guard
class PasswordResetRequestView(PublicPostView):
    throttle_scope = "auth_reset"

    @extend_schema(request=PasswordResetRequestSerializer, responses={204: None, **ERR}, auth=[])
    def post(self, request):
        s = PasswordResetRequestSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        services.request_password_reset(email=s.validated_data["email"])
        return Response(status=status.HTTP_204_NO_CONTENT)  # identical for unknown emails


def _validate_new_password(password, user):
    try:
        validate_password(password, user)
    except DjangoValidationError as exc:
        raise serializers.ValidationError({"new_password": list(exc.messages)}) from exc


@csrf_guard
class PasswordResetConfirmView(PublicPostView):
    throttle_scope = "auth_confirm"

    @extend_schema(request=PasswordResetConfirmSerializer, responses={204: None, **ERR}, auth=[])
    def post(self, request):
        s = PasswordResetConfirmSerializer(data=request.data)
        s.is_valid(raise_exception=True)

        try:
            services.confirm_password_reset(validate=_validate_new_password, **s.validated_data)
        except services.InvalidToken as exc:
            raise exceptions.ValidationError(
                {"token": ["Invalid or expired link."]}, code="invalid_token") from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


class EmailVerifyRequestView(ThrottledAuthedView):
    throttle_scope = "auth_verify"

    @extend_schema(request=None, responses={204: None, **ERR})
    def post(self, request):
        if not request.user.is_email_verified:
            services.send_verification_email(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


@csrf_guard
class EmailVerifyConfirmView(PublicPostView):
    throttle_scope = "auth_confirm"

    @extend_schema(request=EmailVerifyConfirmSerializer, responses={204: None, **ERR}, auth=[])
    def post(self, request):
        s = EmailVerifyConfirmSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            services.confirm_email_verification(**s.validated_data)
        except services.InvalidToken as exc:
            raise exceptions.ValidationError(
                {"token": ["Invalid or expired link."]}, code="invalid_token") from exc
        return Response(status=status.HTTP_204_NO_CONTENT)

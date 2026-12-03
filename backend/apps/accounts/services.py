"""Auth use-cases. Views stay thin; business rules live here."""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from .emails import send_template
from .tokens import email_verification_token

User = get_user_model()


class InvalidToken(Exception):
    pass


def _link(path: str, user, generator) -> str:
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = generator.make_token(user)
    return f"{settings.FRONTEND_URL}{path}?uid={uid}&token={token}"


def _user_from_uid(uid: str):
    try:
        return User.objects.get(pk=force_str(urlsafe_base64_decode(uid)), is_active=True)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None


def send_verification_email(user) -> None:
    send_template(user, "verify", _link("/verify-email", user, email_verification_token))


def send_password_reset_email(user) -> None:
    send_template(user, "reset", _link("/reset-password", user, default_token_generator))


def register_user(*, email: str, name: str, password: str, locale: str) -> None:
    """Never reveals whether the email already exists (anti-enumeration)."""
    existing = User.objects.filter(email=email).first()
    if existing is None:
        try:
            with transaction.atomic():
                user = User.objects.create_user(email=email, password=password, name=name, locale=locale)
        except IntegrityError:  # concurrent registration with the same email
            existing = User.objects.filter(email=email).first()
        else:
            send_verification_email(user)
            return
    if existing is not None and existing.is_active:
        send_template(existing, "exists", f"{settings.FRONTEND_URL}/login")


def request_password_reset(*, email: str) -> None:
    user = User.objects.filter(email=email, is_active=True).first()
    if user is not None:
        send_password_reset_email(user)


def confirm_password_reset(*, uid: str, token: str, new_password: str, validate) -> None:
    user = _user_from_uid(uid)
    if user is None or not default_token_generator.check_token(user, token):
        raise InvalidToken
    validate(new_password, user)
    user.set_password(new_password)
    user.save(update_fields=["password", "updated_at"])


def confirm_email_verification(*, uid: str, token: str) -> None:
    user = _user_from_uid(uid)
    if user is None or not email_verification_token.check_token(user, token):
        raise InvalidToken
    user.email_verified_at = timezone.now()
    user.save(update_fields=["email_verified_at", "updated_at"])

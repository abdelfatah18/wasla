"""Transactional email texts (Arabic + English)."""
from django.conf import settings
from django.core.mail import send_mail

MESSAGES = {
    "verify": {
        "en": ("Verify your WASLA email", "Hi {name},\n\nConfirm your email address:\n{link}\n\nIf you didn't create a WASLA account, ignore this message."),
        "ar": ("تأكيد بريدك الإلكتروني في وصلة", "أهلًا {name}،\n\nأكّد بريدك الإلكتروني من الرابط:\n{link}\n\nلو ماسجلتش في وصلة تجاهل الرسالة دي."),
    },
    "reset": {
        "en": ("Reset your WASLA password", "Hi {name},\n\nReset your password:\n{link}\n\nThe link expires in 24 hours. If you didn't ask for this, ignore this message."),
        "ar": ("إعادة تعيين كلمة مرور وصلة", "أهلًا {name}،\n\nلإعادة تعيين كلمة المرور:\n{link}\n\nالرابط صالح 24 ساعة. لو ماطلبتش ده تجاهل الرسالة."),
    },
    "exists": {
        "en": ("Someone tried to register with your email", "Hi {name},\n\nA sign-up was attempted with your email, which already has a WASLA account. If it was you, log in or reset your password:\n{link}"),
        "ar": ("محاولة تسجيل بنفس بريدك الإلكتروني", "أهلًا {name}،\n\nحد حاول يسجّل ببريدك وعندك حساب فعلًا في وصلة. لو كنت إنت، سجّل دخول أو اعمل إعادة تعيين لكلمة المرور:\n{link}"),
    },
}


def send_template(user, key: str, link: str) -> None:
    locale = user.locale if user.locale in ("ar", "en") else "en"
    subject, body = MESSAGES[key][locale]
    send_mail(
        subject,
        body.format(name=user.name, link=link),
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )

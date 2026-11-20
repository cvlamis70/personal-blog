"""Email verification: proving that whoever registered an account owns its email.

How it works
------------
* ``users.views.register`` creates the account **inactive** (``is_active=False``)
  together with an *unverified* allauth ``EmailAddress`` row, and emails a
  confirmation link. Inactive accounts can't log in.
* The link (``/confirm-email/<uid>/<token>/``) is signed with ``SECRET_KEY``
  (same mechanism as password-reset links), expires after
  ``settings.PASSWORD_RESET_TIMEOUT`` (3 days) and stops working once used.
* Confirming activates the account and marks the email verified. Any other
  *unconfirmed* accounts that registered the same email are deleted: they were
  someone else trying to use an address they don't own.
* Unconfirmed accounts never block anyone: registering (or signing in with
  Google) with an email held only by unconfirmed accounts is allowed.
  ``manage.py delete_unconfirmed_users`` removes ones that were never confirmed.

Accounts that existed before verification was added (and accounts made with
``createsuperuser``) stay active; their owners can confirm their email from
the Account page.
"""
from datetime import timedelta

from allauth.account.models import EmailAddress
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.cache import cache
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

# How often the same address can be sent a confirmation email.
RESEND_COOLDOWN_SECONDS = 60


# ---------- state ----------

def is_email_verified(user):
    """True if the user's current email has been confirmed (by link or by Google)."""
    if not user.email:
        return False
    return EmailAddress.objects.filter(user=user, email__iexact=user.email, verified=True).exists()


def is_unconfirmed(user):
    """A registration that was never confirmed.

    Inactive, never logged in, and with an unverified address recorded by
    ``register``. This deliberately excludes accounts an admin deactivated,
    and admins (superusers and staff) are never treated as unconfirmed, so
    they're never deleted or replaced.
    """
    return (
        not user.is_superuser
        and not user.is_staff
        and not user.is_active
        and user.last_login is None
        and EmailAddress.objects.filter(user=user, verified=False).exists()
        and not EmailAddress.objects.filter(user=user, verified=True).exists()
    )


def unconfirmed_users_with_email(email):
    return [u for u in User.objects.filter(email__iexact=email, is_active=False) if is_unconfirmed(u)]


def email_taken(email):
    """True if an account that counts (active, or deactivated by an admin) uses this email.

    Unconfirmed registrations don't count: their owner never proved the address.
    """
    return any(not is_unconfirmed(u) for u in User.objects.filter(email__iexact=email))


# ---------- creating, confirming, cleaning up ----------

def create_unconfirmed_user(username, email, password):
    user = User.objects.create_user(username=username, email=email, password=password, is_active=False)
    EmailAddress.objects.create(user=user, email=email.lower(), primary=True, verified=False)
    return user


@transaction.atomic
def confirm_email(user):
    """Activate the account and mark its email verified.

    Returns False if another account has already verified this address.
    """
    others = User.objects.filter(email__iexact=user.email).exclude(pk=user.pk)
    if EmailAddress.objects.filter(email__iexact=user.email, verified=True).exclude(user=user).exists():
        return False
    # someone else's unconfirmed registrations with this address
    for other in others:
        if is_unconfirmed(other):
            other.delete()

    address = EmailAddress.objects.filter(user=user, email__iexact=user.email).first()
    if address is None:
        address = EmailAddress(user=user, email=user.email.lower())
    has_other_primary = EmailAddress.objects.filter(user=user, primary=True).exclude(pk=address.pk).exists()
    address.verified = True
    address.primary = address.primary or not has_other_primary
    try:
        with transaction.atomic():
            address.save()
    except IntegrityError:
        return False

    if not user.is_active:
        user.is_active = True
        user.save(update_fields=['is_active'])
    return True


def delete_stale_unconfirmed_users(older_than=None):
    """Delete registrations that were never confirmed and whose link has expired."""
    older_than = older_than or timedelta(seconds=settings.PASSWORD_RESET_TIMEOUT)
    cutoff = timezone.now() - older_than
    stale = [u for u in User.objects.filter(is_active=False, last_login__isnull=True, date_joined__lt=cutoff) if is_unconfirmed(u)]
    for user in stale:
        user.delete()
    return len(stale)


# ---------- links and emails ----------

class EmailConfirmationTokenGenerator(PasswordResetTokenGenerator):
    """Like password-reset tokens, but only valid for confirming an email.

    The hash covers the account's active flag, its email and whether that email
    is verified, so a link stops working once used or if the email changes.
    """
    key_salt = 'users.verification.EmailConfirmationTokenGenerator'

    def _make_hash_value(self, user, timestamp):
        return f'{user.pk}{user.is_active}{(user.email or "").lower()}{is_email_verified(user)}{timestamp}'


confirmation_tokens = EmailConfirmationTokenGenerator()


def user_from_uidb64(uidb64):
    try:
        return User.objects.get(pk=urlsafe_base64_decode(uidb64).decode())
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None


def confirmation_url(request, user):
    path = reverse('confirm-email', args=[
        urlsafe_base64_encode(force_bytes(user.pk)),
        confirmation_tokens.make_token(user),
    ])
    return request.build_absolute_uri(path)


def send_confirmation_email(request, user):
    """Email the confirmation link. Raises if the mail server rejects it."""
    days = settings.PASSWORD_RESET_TIMEOUT // 86400
    context = {
        'user': user,
        'confirm_url': confirmation_url(request, user),
        'site_name': request.get_host(),
        'expiry': f'{days} day{"s" if days != 1 else ""}' if days else 'a few hours',
        'activating': not user.is_active,
    }
    subject = render_to_string('users/emails/confirm_email_subject.txt', context).strip()
    body = render_to_string('users/emails/confirm_email.txt', context)
    send_mail(subject, body, None, [user.email])


def resend_allowed(email):
    """Simple throttle so the resend form can't be used to flood an inbox."""
    key = f'email-confirmation-sent:{email.lower()}'
    return cache.add(key, True, RESEND_COOLDOWN_SECONDS)

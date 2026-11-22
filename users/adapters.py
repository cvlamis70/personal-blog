"""
django-allauth hooks for "Continue with Google" sign-in.

Password login and sign-up stay in users.views and allauth is only used for the
Google flow (settings.SOCIALACCOUNT_ONLY = True).

Rules
-----
1. A Google sign-in whose email already belongs to a blog account is refused.
   The owner logs in with their username and password and links Google from
   the Account page ("Connect Google account"). After that, Google signs them
   in. (Registrations that were never confirmed don't count since they get deleted.)

2. A Google account can be linked to only one blog user. On a first Google
   sign-up, if the username made from the email is taken, the person is asked
   to choose another one (socialaccount/signup.html).

3. Admins (superusers and staff) never use Google and so they cannot sign in with it,
   sign up with it, or link it. They log in with their username and password.
"""
import re
import unicodedata

from allauth.account.adapter import DefaultAccountAdapter
from allauth.account.utils import user_email, user_field, user_username
from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.shortcuts import redirect
from django.urls import reverse

from users import verification
from users.usernames import RESERVED_USERNAME_MESSAGE, is_reserved_username

EMAIL_IN_USE_MESSAGE = (
    'An account with this email already exists. Log in with your username and password, '
    'then connect Google from your Account page.'
)
ADMIN_LOGIN_MESSAGE = 'Admin accounts must log in with their username and password.'
ADMIN_CONNECT_MESSAGE = "Admin accounts can't be linked to Google."


def is_admin(user):
    return bool(user and user.is_authenticated and (user.is_superuser or user.is_staff))


def refuse(request, message, to):
    messages.info(request, message)
    raise ImmediateHttpResponse(redirect(to))


def username_from_email(email, fallbacks=()):
    """`Jane.Doe+blog@gmail.com` -> `jane.doeblog` (Django-valid characters only)."""
    for text in (email.split('@')[0], *fallbacks):
        text = unicodedata.normalize('NFKD', text or '').encode('ascii', 'ignore').decode('ascii')
        text = re.sub(r'[^\w.@+-]', '', text.lower())[:150]
        if text:
            return text
    return 'user'


class AccountAdapter(DefaultAccountAdapter):
    def clean_username(self, username, shallow=False):
        # used by the Google "Choose a username" form and allauth's own checks
        username = super().clean_username(username, shallow=shallow)
        if is_reserved_username(username):
            raise ValidationError(RESERVED_USERNAME_MESSAGE)
        return username

    def get_login_redirect_url(self, request):
        # same destination as users.views.login for regular users
        # admins never get here as they cannot use Google for sign-in or linking.
        if request.user.is_superuser:
            return '/admin/'
        return reverse('posts')

    def get_signup_redirect_url(self, request):
        # first Google sign-in (account just created)
        return self.get_login_redirect_url(request)


class SocialAccountAdapter(DefaultSocialAccountAdapter):
    def authenticate_by_email(self, sociallogin):
        """
        Rule 1: never log into an existing account by matching its email.

        Called when this Google account isn't linked to anyone yet.
        """
        if sociallogin.state.get('process') == 'connect':
            # a logged-in user linking Google to their own account
            return None
        for address in sociallogin.email_addresses:
            email = address.email
            # unconfirmed sign-ups never proved they own the address
            for pending in verification.unconfirmed_users_with_email(email):
                pending.delete()
            if User.objects.filter(email__iexact=email).exists():
                refuse(self.request, EMAIL_IN_USE_MESSAGE, 'login')
        return None

    def pre_social_login(self, request, sociallogin):
        """
        Rule 3: checked before anyone is logged in or linked.
        """
        if sociallogin.state.get('process') == 'connect':
            if is_admin(request.user):
                refuse(request, ADMIN_CONNECT_MESSAGE, 'account')
            return
        # a Google account already linked to a user who is (now) an admin
        if sociallogin.is_existing and is_admin(sociallogin.user):
            refuse(request, ADMIN_LOGIN_MESSAGE, 'login')

    def is_auto_signup_allowed(self, request, sociallogin):
        """
        Rule 2: if the username is taken or reserved then ask for another one instead of guessing.
        """
        username = user_username(sociallogin.user)
        if (not username or is_reserved_username(username)
                or User.objects.filter(username__iexact=username).exists()):
            return False
        return super().is_auto_signup_allowed(request, sociallogin)

    def get_connect_redirect_url(self, request, socialaccount):
        # allauth's own "connections" page isn't used
        return reverse('account')

    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        # "jane.doe@gmail.com" -> username "jane.doe" (see is_auto_signup_allowed)
        user_username(user, username_from_email(
            user_email(user) or '',
            (user_field(user, 'first_name'), user_field(user, 'last_name')),
        ))
        return user

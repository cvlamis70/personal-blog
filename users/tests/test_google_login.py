"""Tests for "Continue with Google" (django-allauth).

Google is never contacted: the token exchange and the ID-token check are
patched, so the tests run the real allauth callback with fake Google claims.
"""
from unittest import mock
from urllib.parse import parse_qs, urlparse

from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from django.conf import settings
from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

GOOGLE_ON = dict(
    GOOGLE_LOGIN_ENABLED=True,
    SOCIALACCOUNT_PROVIDERS={'google': {
        **settings.SOCIALACCOUNT_PROVIDERS['google'],
        'APPS': [{'client_id': 'test-client-id', 'secret': 'test-secret', 'key': ''}],
    }},
)
GOOGLE_OFF = dict(
    GOOGLE_LOGIN_ENABLED=False,
    SOCIALACCOUNT_PROVIDERS={'google': {**settings.SOCIALACCOUNT_PROVIDERS['google'], 'APPS': []}},
)

GOOGLE_LOGIN_URL = '/accounts/google/login/'
CALLBACK_URL = '/accounts/google/login/callback/'
SIGNUP_URL = '/accounts/3rdparty/signup/'
ADMIN_LOGIN = 'Admin accounts must log in with their username and password.'
ADMIN_CONNECT = "Admin accounts can't be linked to Google."
PASSWORD = 'Str0ng-Pass-123'
EMAIL_IN_USE = (
    'An account with this email already exists. Log in with your username and password, '
    'then connect Google from your Account page.'
)


def confirmed_user(username, email, **extra):
    """A password account whose email was confirmed (link clicked)."""
    user = User.objects.create_user(username=username, email=email, password=PASSWORD, **extra)
    EmailAddress.objects.create(user=user, email=email, primary=True, verified=True)
    return user


def messages_of(response):
    return [m.message for m in response.wsgi_request._messages]


def google_claims(email='jane.doe@example.com', sub='google-uid-1'):
    return {
        'iss': 'https://accounts.google.com',
        'sub': sub,
        'email': email,
        'email_verified': True,
        'name': 'Jane Doe',
        'given_name': 'Jane',
        'family_name': 'Doe',
    }


@override_settings(**GOOGLE_OFF)
class GoogleButtonHiddenTests(TestCase):
    def test_login_page_has_no_google_button(self):
        response = self.client.get(reverse('login'))
        self.assertNotContains(response, 'data-google-url')
        self.assertNotContains(response, 'Continue with Google')

    def test_register_page_has_no_google_button(self):
        response = self.client.get(reverse('register'))
        self.assertNotContains(response, 'data-google-url')


@override_settings(**GOOGLE_ON)
class GoogleButtonShownTests(TestCase):
    def test_login_page_has_google_button(self):
        response = self.client.get(reverse('login'))
        self.assertContains(response, f'data-google-url="{GOOGLE_LOGIN_URL}?process=login"')
        # no-JS fallback form
        self.assertContains(response, 'Continue with Google')

    def test_register_page_has_google_button(self):
        response = self.client.get(reverse('register'))
        self.assertContains(response, 'data-google-url=')


@override_settings(**GOOGLE_ON)
class GoogleFlowTests(TestCase):
    def start(self, process='login'):
        """POST the Google button; returns the query string sent to Google."""
        response = self.client.post(f'{GOOGLE_LOGIN_URL}?process={process}')
        self.assertEqual(response.status_code, 302)
        location = urlparse(response['Location'])
        self.assertEqual(location.netloc, 'accounts.google.com')
        return parse_qs(location.query)

    def finish(self, claims, process='login'):
        """Simulate Google redirecting back to the callback with a code."""
        state = self.start(process)['state'][0]
        token = {'access_token': 'fake-access-token', 'id_token': 'fake-id-token', 'expires_in': 3600}
        with mock.patch(
            'allauth.socialaccount.providers.oauth2.client.OAuth2Client.get_access_token',
            return_value=token,
        ), mock.patch(
            'allauth.socialaccount.providers.google.views._verify_and_decode',
            return_value=claims,
        ):
            return self.client.get(CALLBACK_URL, {'code': 'fake-code', 'state': state})

    def test_redirect_to_google_uses_state_and_pkce(self):
        query = self.start()
        self.assertEqual(query['client_id'], ['test-client-id'])
        self.assertIn('state', query)
        self.assertIn('code_challenge', query)
        self.assertEqual(query['code_challenge_method'], ['S256'])
        self.assertTrue(query['redirect_uri'][0].endswith(CALLBACK_URL))

    def test_get_shows_confirm_page_instead_of_starting_login(self):
        response = self.client.get(GOOGLE_LOGIN_URL)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'socialaccount/login.html')
        self.assertContains(response, 'data-component="InfoPanel"')

    def test_new_google_user_is_created_and_logged_in(self):
        response = self.finish(google_claims())
        self.assertRedirects(response, reverse('posts'), fetch_redirect_response=False)
        user = User.objects.get(email='jane.doe@example.com')
        self.assertEqual(user.username, 'jane.doe')
        self.assertFalse(user.has_usable_password())
        self.assertTrue(SocialAccount.objects.filter(user=user, provider='google').exists())
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    # ----- rule 2: username made from the email is taken -> choose another -----

    def test_username_taken_asks_for_another(self):
        User.objects.create_user(username='jane.doe', email='someone-else@example.com', password=PASSWORD)
        response = self.finish(google_claims())
        self.assertRedirects(response, SIGNUP_URL, fetch_redirect_response=False)
        self.assertFalse(User.objects.filter(email='jane.doe@example.com').exists())
        self.assertNotIn('_auth_user_id', self.client.session)

        page = self.client.get(SIGNUP_URL)
        self.assertTemplateUsed(page, 'socialaccount/signup.html')
        self.assertContains(page, 'data-component="ChooseUsername"')
        self.assertContains(page, 'value="jane.doe"')

        # trying another taken name keeps the person on the form
        page = self.client.post(SIGNUP_URL, {'username': 'JANE.DOE'})
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'data-error-for="username"')

        response = self.client.post(SIGNUP_URL, {'username': 'jane-writes'})
        self.assertRedirects(response, reverse('posts'), fetch_redirect_response=False)
        user = User.objects.get(username='jane-writes')
        self.assertEqual(user.email, 'jane.doe@example.com')
        self.assertTrue(SocialAccount.objects.filter(user=user, provider='google').exists())
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_email_cannot_be_changed_on_choose_username_form(self):
        User.objects.create_user(username='jane.doe', email='someone-else@example.com', password=PASSWORD)
        self.finish(google_claims())
        self.client.post(SIGNUP_URL, {'username': 'jane2', 'email': 'attacker@example.com'})
        self.assertEqual(User.objects.get(username='jane2').email, 'jane.doe@example.com')

    def test_google_account_is_linked_to_only_one_user(self):
        # jane signs up with Google...
        self.finish(google_claims(email='jane.doe@gmail.com'))
        jane = User.objects.get(email='jane.doe@gmail.com')
        self.client.logout()
        # ...then bob tries to connect the same Google account to his account
        bob = User.objects.create_user(username='bob', email='bob@example.com', password=PASSWORD)
        self.client.force_login(bob)
        response = self.finish(google_claims(email='jane.doe@gmail.com'), process='connect')
        self.assertRedirects(response, reverse('account'), fetch_redirect_response=False)
        self.assertIn('The third-party account is already connected to a different account.', messages_of(response))
        self.assertEqual(SocialAccount.objects.get(provider='google').user, jane)

    # ----- rule 1: the Google email already belongs to a blog account -----

    def test_existing_account_with_same_email_is_refused(self):
        for confirmed in (False, True):
            with self.subTest(confirmed=confirmed):
                User.objects.all().delete()
                maker = confirmed_user if confirmed else (
                    lambda u, e: User.objects.create_user(username=u, email=e, password=PASSWORD))
                existing = maker('jane', 'jane.doe@gmail.com')
                response = self.finish(google_claims(email='JANE.DOE@gmail.com'))
                self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
                self.assertIn(EMAIL_IN_USE, messages_of(response))
                self.assertNotIn('_auth_user_id', self.client.session)
                self.assertFalse(SocialAccount.objects.exists())
                self.assertEqual(User.objects.count(), 1)
                existing.refresh_from_db()
                self.assertTrue(existing.check_password(PASSWORD))

    def test_deactivated_account_with_same_email_is_refused(self):
        confirmed_user('jane', 'jane.doe@gmail.com', is_active=False)
        response = self.finish(google_claims(email='jane.doe@gmail.com'))
        self.assertIn(EMAIL_IN_USE, messages_of(response))
        self.assertEqual(User.objects.count(), 1)

    def test_unconfirmed_registration_is_replaced(self):
        # someone registered with this address but never confirmed it
        squatter = User.objects.create_user(username='hacker', email='jane.doe@gmail.com', password=PASSWORD, is_active=False)
        EmailAddress.objects.create(user=squatter, email='jane.doe@gmail.com', primary=True, verified=False)
        response = self.finish(google_claims(email='jane.doe@gmail.com'))
        self.assertRedirects(response, reverse('posts'), fetch_redirect_response=False)
        self.assertFalse(User.objects.filter(username='hacker').exists())
        self.assertTrue(User.objects.get(email='jane.doe@gmail.com').is_active)

    def test_connect_from_account_page_then_google_signs_in(self):
        user = User.objects.create_user(username='jane', email='jane.doe@gmail.com', password=PASSWORD)
        self.client.force_login(user)
        response = self.finish(google_claims(email='jane.doe@gmail.com'), process='connect')
        self.assertRedirects(response, reverse('account'), fetch_redirect_response=False)
        self.assertTrue(SocialAccount.objects.filter(user=user, provider='google').exists())
        user.refresh_from_db()
        self.assertTrue(user.check_password(PASSWORD))
        # from now on Google signs into this account
        self.client.logout()
        response = self.finish(google_claims(email='jane.doe@gmail.com'))
        self.assertRedirects(response, reverse('posts'), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_account_page_offers_connect_button(self):
        user = User.objects.create_user(username='jane', email='jane@example.com', password=PASSWORD)
        self.client.force_login(user)
        response = self.client.get(reverse('account'))
        self.assertContains(response, 'data-google-connect-url="/accounts/google/login/?process=connect"')

    # ----- rule 3: admins never use Google -----

    def test_admin_email_cannot_sign_in_with_google(self):
        User.objects.create_superuser(username='boss', email='boss@gmail.com', password=PASSWORD)
        response = self.finish(google_claims(email='boss@gmail.com', sub='google-uid-boss'))
        self.assertIn(EMAIL_IN_USE, messages_of(response))
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertFalse(SocialAccount.objects.exists())

    def test_admin_cannot_connect_google(self):
        for kind in ('superuser', 'staff'):
            with self.subTest(kind=kind):
                admin = User.objects.create_user(
                    username=f'boss-{kind}', email=f'{kind}@example.com', password=PASSWORD,
                    is_superuser=kind == 'superuser', is_staff=True)
                self.client.force_login(admin)
                self.assertNotContains(self.client.get(reverse('account')), 'data-google-connect-url')
                response = self.finish(google_claims(email=f'boss-{kind}@gmail.com', sub=f'uid-{kind}'), process='connect')
                self.assertRedirects(response, reverse('account'), fetch_redirect_response=False)
                self.assertIn(ADMIN_CONNECT, messages_of(response))
                self.assertFalse(SocialAccount.objects.filter(user=admin).exists())

    def test_google_user_promoted_to_admin_can_no_longer_use_google(self):
        self.finish(google_claims(email='jane.doe@gmail.com'))
        user = User.objects.get(email='jane.doe@gmail.com')
        user.is_staff = True
        user.save()
        self.client.logout()
        response = self.finish(google_claims(email='jane.doe@gmail.com'))
        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
        self.assertIn(ADMIN_LOGIN, messages_of(response))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_admin_still_logs_in_with_password(self):
        User.objects.create_superuser(username='boss', email='boss@gmail.com', password=PASSWORD)
        response = self.client.post(reverse('login'), {'username': 'boss', 'password': PASSWORD})
        self.assertRedirects(response, '/admin/', fetch_redirect_response=False)

    def test_returning_google_user_logs_into_same_account(self):
        self.finish(google_claims())
        self.client.logout()
        self.finish(google_claims())
        self.assertEqual(User.objects.filter(email='jane.doe@example.com').count(), 1)

    def test_cancelled_login_shows_styled_page(self):
        state = self.start()['state'][0]
        response = self.client.get(CALLBACK_URL, {'error': 'access_denied', 'state': state})
        # allauth redirects to its "cancelled" page, rendered with our template
        response = self.client.get(response['Location']) if response.status_code == 302 else response
        self.assertTemplateUsed(response, 'socialaccount/login_cancelled.html')
        self.assertContains(response, 'Sign-in cancelled')

    def test_bad_state_shows_error_page(self):
        response = self.client.get(CALLBACK_URL, {'code': 'fake-code', 'state': 'forged'})
        self.assertTemplateUsed(response, 'socialaccount/authentication_error.html')
        self.assertFalse('_auth_user_id' in self.client.session)


class AllauthPagesNotExposedTests(TestCase):
    def test_allauth_login_redirects_to_blog_login(self):
        response = self.client.get('/accounts/login/')
        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)

    def test_allauth_signup_is_disabled(self):
        self.assertEqual(self.client.get('/accounts/signup/').status_code, 404)

    def test_allauth_password_reset_is_disabled(self):
        self.assertEqual(self.client.get('/accounts/password/reset/').status_code, 404)


class GoogleUserAccountTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='googler', email='googler@example.com')
        self.user.set_unusable_password()
        self.user.save()
        self.client.force_login(self.user)

    def test_account_page_marks_google_sign_in(self):
        response = self.client.get(reverse('account'))
        self.assertContains(response, 'data-has-password="0"')

    def test_change_password_redirects_to_account(self):
        response = self.client.get(reverse('change-password'))
        self.assertRedirects(response, reverse('account'))
        messages = [m.message for m in response.wsgi_request._messages]
        self.assertIn('Your account uses Google sign-in, so it has no password to change.', messages)

    def test_password_user_still_sees_change_password(self):
        password_user = User.objects.create_user(username='classic', email='classic@example.com', password='Str0ng-Pass-123')
        self.client.force_login(password_user)
        self.assertContains(self.client.get(reverse('account')), 'data-has-password="1"')
        self.assertEqual(self.client.get(reverse('change-password')).status_code, 200)

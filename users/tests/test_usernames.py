"""Reserved usernames: "admin" and its variations can't be chosen by the public."""
import os
from io import StringIO
from unittest import mock

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from users.usernames import RESERVED_USERNAME_MESSAGE, is_reserved_username
from users.tests.test_google_login import GOOGLE_ON, GoogleFlowTests, SIGNUP_URL, google_claims

PASSWORD = 'Str0ng-Pass-123'

BLOCKED = [
    'admin', 'Admin', 'ADMIN', 'administrator', 'sysadmin', 'admin123', 'the_admin', 'myAdminAccount',
    'ad.min', 'a_d_m_i_n', 'a-d-m-i-n', 'a.d.m.i.n', 'ad+min', 'ad@min',
    '4dmin', '@dmin', 'adm1n', 'admln', 'adm!n', '4dm1n', 'adrnin',
    'aadmin', 'addmiin', 'aaddmmiinn',
    'àdmín', 'A D M I N', 'admin',  # accented, fullwidth, Cyrillic "а"
]
ALLOWED = ['jane', 'jane.doe', 'admiral', 'madame', 'domain', 'mandolin', 'cvlamis70', 'dan_min', 'ad_hoc_min']


class ReservedWordTests(SimpleTestCase):
    def test_variations_are_reserved(self):
        for username in BLOCKED:
            with self.subTest(username=username):
                self.assertTrue(is_reserved_username(username))

    def test_ordinary_names_are_allowed(self):
        for username in ALLOWED:
            with self.subTest(username=username):
                self.assertFalse(is_reserved_username(username))


class RegisterTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_register_rejects_reserved_usernames(self):
        for username in ('admin', 'Site.Admin', '4dm1n'):
            with self.subTest(username=username):
                response = self.client.post(reverse('register'), {
                    'username': username, 'email': 'x@example.com', 'password': PASSWORD})
                self.assertRedirects(response, reverse('register'), fetch_redirect_response=False)
                self.assertIn(RESERVED_USERNAME_MESSAGE, [m.message for m in response.wsgi_request._messages])
                self.assertFalse(User.objects.exists())
                self.assertEqual(mail.outbox, [])

    def test_register_allows_ordinary_names(self):
        response = self.client.post(reverse('register'), {
            'username': 'admiral', 'email': 'admiral@example.com', 'password': PASSWORD})
        self.assertRedirects(response, reverse('confirm-email-sent'))


class ManualAdminCreationTests(TestCase):
    """The reserved word only applies to the public; admins are created by hand."""

    def test_createsuperuser_can_use_admin(self):
        env = {'DJANGO_SUPERUSER_PASSWORD': PASSWORD}
        with mock.patch.dict(os.environ, env):
            call_command('createsuperuser', '--noinput', username='admin', email='admin@example.com', stdout=StringIO())
        self.assertTrue(User.objects.get(username='admin').is_superuser)

    def test_admin_named_admin_logs_in_with_password(self):
        User.objects.create_superuser(username='admin', email='admin@example.com', password=PASSWORD)
        response = self.client.post(reverse('login'), {'username': 'admin', 'password': PASSWORD})
        self.assertRedirects(response, '/admin/', fetch_redirect_response=False)


@override_settings(**GOOGLE_ON)
class GoogleReservedUsernameTests(TestCase):
    start = GoogleFlowTests.start
    finish = GoogleFlowTests.finish

    def test_reserved_suggestion_asks_for_another_username(self):
        # admin.team@gmail.com would become username "admin.team"
        response = self.finish(google_claims(email='admin.team@gmail.com'))
        self.assertRedirects(response, SIGNUP_URL, fetch_redirect_response=False)
        self.assertFalse(User.objects.exists())
        page = self.client.get(SIGNUP_URL)
        self.assertContains(page, 'data-suggestion-problem="This username isn&#x27;t allowed.')

        response = self.client.post(SIGNUP_URL, {'username': 'team.lead'})
        self.assertRedirects(response, reverse('posts'), fetch_redirect_response=False)
        self.assertEqual(User.objects.get(email='admin.team@gmail.com').username, 'team.lead')

    def test_choose_username_rejects_reserved_names(self):
        User.objects.create_user(username='jane.doe', email='other@example.com', password=PASSWORD)
        self.finish(google_claims())
        for username in ('admin', 'Adm1n_Jane', 'ａｄｍｉｎ'):
            with self.subTest(username=username):
                page = self.client.post(SIGNUP_URL, {'username': username})
                self.assertEqual(page.status_code, 200)
                self.assertContains(page, 'data-error-for="username"')
        self.assertEqual(User.objects.count(), 1)

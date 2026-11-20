"""Tests for email confirmation at registration (users/verification.py)."""
import re
from datetime import timedelta
from io import StringIO
from unittest import mock

from allauth.account.models import EmailAddress
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from users import verification

PASSWORD = 'Str0ng-Pass-123'


def messages_of(response):
    return [m.message for m in response.wsgi_request._messages]


class VerificationTestCase(TestCase):
    def setUp(self):
        cache.clear()  # resend cooldowns

    def register(self, username='jane', email='jane@example.com', password=PASSWORD):
        return self.client.post(reverse('register'), {'username': username, 'email': email, 'password': password})

    def link_from_last_email(self):
        match = re.search(r'https?://[^/\s]+(/confirm-email/[^\s]+/)', mail.outbox[-1].body)
        self.assertIsNotNone(match, mail.outbox[-1].body)
        return match.group(1)


class RegistrationTests(VerificationTestCase):
    def test_register_creates_inactive_account_and_sends_link(self):
        response = self.register()
        self.assertRedirects(response, reverse('confirm-email-sent'))
        user = User.objects.get(username='jane')
        self.assertFalse(user.is_active)
        self.assertTrue(verification.is_unconfirmed(user))
        self.assertTrue(EmailAddress.objects.filter(user=user, email='jane@example.com', verified=False).exists())
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['jane@example.com'])
        self.assertIn('/confirm-email/', mail.outbox[0].body)

    def test_check_email_page_shows_the_address(self):
        response = self.register(email='jane@example.com')
        response = self.client.get(response.url)
        self.assertContains(response, 'We sent a confirmation link to jane@example.com.')

    def test_cannot_log_in_before_confirming(self):
        self.register()
        response = self.client.post(reverse('login'), {'username': 'jane', 'password': PASSWORD})
        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
        self.assertIn('Please confirm your email address before logging in.', messages_of(response))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_wrong_password_does_not_reveal_unconfirmed_state(self):
        self.register()
        response = self.client.post(reverse('login'), {'username': 'jane', 'password': 'wrong-password'})
        self.assertEqual(messages_of(response), ['Invalid credentials'])

    def test_email_send_failure_creates_no_account(self):
        with mock.patch('users.verification.send_mail', side_effect=OSError('smtp down')), \
                self.assertLogs('users.views', 'ERROR'):
            response = self.register()
        self.assertRedirects(response, reverse('register'), fetch_redirect_response=False)
        self.assertFalse(User.objects.filter(username='jane').exists())
        self.assertIn("We couldn't send the confirmation email. Please try again later.", messages_of(response))

    def test_email_used_by_active_account_is_rejected_case_insensitively(self):
        User.objects.create_user(username='owner', email='jane@example.com', password=PASSWORD)
        response = self.register(email='JANE@example.com')
        self.assertIn('Email already exists', messages_of(response))
        self.assertFalse(User.objects.filter(username='jane').exists())


class ConfirmLinkTests(VerificationTestCase):
    def setUp(self):
        super().setUp()
        self.register()
        self.user = User.objects.get(username='jane')
        self.link = self.link_from_last_email()

    def test_get_shows_button_without_activating(self):
        response = self.client.get(self.link)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['validlink'])
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_post_activates_and_allows_login(self):
        response = self.client.post(self.link)
        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
        self.assertIn('Your email address is confirmed. You can now log in.', messages_of(response))
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)
        self.assertTrue(verification.is_email_verified(self.user))
        response = self.client.post(reverse('login'), {'username': 'jane', 'password': PASSWORD})
        self.assertRedirects(response, reverse('posts'), fetch_redirect_response=False)

    def test_link_works_only_once(self):
        self.client.post(self.link)
        response = self.client.get(self.link)
        self.assertFalse(response.context['validlink'])
        self.assertContains(response, "This link doesn")

    def test_tampered_link_is_rejected(self):
        response = self.client.post(self.link[:-3] + 'abc/')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['validlink'])
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    @override_settings(PASSWORD_RESET_TIMEOUT=-1)
    def test_expired_link_is_rejected(self):
        response = self.client.post(self.link)
        self.assertFalse(response.context['validlink'])

    def test_link_stops_working_if_email_changes(self):
        self.user.email = 'other@example.com'
        self.user.save()
        self.assertFalse(self.client.get(self.link).context['validlink'])


class EmailSquattingTests(VerificationTestCase):
    """Someone registers with an address they don't own."""

    def test_unconfirmed_registration_does_not_block_the_real_owner(self):
        self.register(username='hacker', email='victim@example.com')
        attacker_link = self.link_from_last_email()

        response = self.register(username='victim', email='victim@example.com')
        self.assertRedirects(response, reverse('confirm-email-sent'))
        victim_link = self.link_from_last_email()

        # the owner confirms from their inbox: the impostor's account is removed
        self.client.post(victim_link)
        self.assertTrue(User.objects.get(username='victim').is_active)
        self.assertFalse(User.objects.filter(username='hacker').exists())
        # and the impostor's link (which only the inbox owner received) is dead
        self.assertFalse(self.client.get(attacker_link).context['validlink'])

    def test_impostor_cannot_log_in(self):
        self.register(username='hacker', email='victim@example.com')
        response = self.client.post(reverse('login'), {'username': 'hacker', 'password': PASSWORD})
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertIn('Please confirm your email address before logging in.', messages_of(response))

    def test_password_reset_is_not_sent_to_unconfirmed_accounts(self):
        self.register(username='hacker', email='victim@example.com')
        mail.outbox.clear()
        self.client.post(reverse('reset_password'), {'email': 'victim@example.com'})
        self.assertEqual(mail.outbox, [])


class ResendTests(VerificationTestCase):
    def test_resend_sends_new_link_for_unconfirmed_account(self):
        self.register()
        cache.clear()
        mail.outbox.clear()
        response = self.client.post(reverse('resend-confirmation'), {'email': 'jane@example.com'})
        self.assertRedirects(response, reverse('confirm-email-sent'))
        self.assertEqual(len(mail.outbox), 1)

    def test_unknown_email_gets_the_same_response_but_no_email(self):
        response = self.client.post(reverse('resend-confirmation'), {'email': 'nobody@example.com'})
        self.assertRedirects(response, reverse('confirm-email-sent'))
        self.assertEqual(mail.outbox, [])

    def test_active_account_gets_no_email(self):
        User.objects.create_user(username='active', email='active@example.com', password=PASSWORD)
        self.client.post(reverse('resend-confirmation'), {'email': 'active@example.com'})
        self.assertEqual(mail.outbox, [])

    def test_resend_is_throttled(self):
        self.register()  # sending at registration starts the cooldown
        mail.outbox.clear()
        self.client.post(reverse('resend-confirmation'), {'email': 'jane@example.com'})
        self.assertEqual(mail.outbox, [])

    def test_invalid_email_shows_error(self):
        response = self.client.post(reverse('resend-confirmation'), {'email': 'not-an-email'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-error-for="email"')


class ExistingAccountTests(VerificationTestCase):
    """Accounts from before email confirmation, and admin-deactivated ones."""

    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user(username='legacy', email='legacy@example.com', password=PASSWORD)

    def test_existing_accounts_still_log_in(self):
        response = self.client.post(reverse('login'), {'username': 'legacy', 'password': PASSWORD})
        self.assertRedirects(response, reverse('posts'), fetch_redirect_response=False)

    def test_account_page_offers_confirmation(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('account'))
        self.assertContains(response, 'data-email-verified="0"')

    def test_confirm_from_account_page(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('verify-email'))
        self.assertRedirects(response, reverse('account'))
        self.assertEqual(len(mail.outbox), 1)
        response = self.client.post(self.link_from_last_email())
        self.assertRedirects(response, reverse('account'))
        self.assertTrue(verification.is_email_verified(self.user))
        self.assertContains(self.client.get(reverse('account')), 'data-email-verified="1"')

    def test_verify_email_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('verify-email')).status_code, 405)

    def test_deactivated_account_is_not_treated_as_unconfirmed(self):
        self.user.last_login = timezone.now()
        self.user.is_active = False
        self.user.save()
        self.assertFalse(verification.is_unconfirmed(self.user))
        response = self.client.post(reverse('login'), {'username': 'legacy', 'password': PASSWORD})
        self.assertEqual(messages_of(response), ['Invalid credentials'])
        # and its email still can't be registered again
        response = self.register(email='legacy@example.com')
        self.assertIn('Email already exists', messages_of(response))


class CleanupCommandTests(VerificationTestCase):
    def test_deletes_only_stale_unconfirmed_registrations(self):
        self.register(username='old', email='old@example.com')
        cache.clear()
        self.register(username='fresh', email='fresh@example.com')
        User.objects.filter(username='old').update(date_joined=timezone.now() - timedelta(days=4))
        legacy = User.objects.create_user(username='legacy', email='legacy@example.com', password=PASSWORD)
        disabled = User.objects.create_user(username='disabled', email='d@example.com', password=PASSWORD, is_active=False)
        User.objects.filter(pk__in=[legacy.pk, disabled.pk]).update(date_joined=timezone.now() - timedelta(days=30))

        out = StringIO()
        call_command('delete_unconfirmed_users', stdout=out)

        self.assertIn('Deleted 1', out.getvalue())
        self.assertFalse(User.objects.filter(username='old').exists())
        for username in ('fresh', 'legacy', 'disabled'):
            self.assertTrue(User.objects.filter(username=username).exists(), username)


class AdminTests(VerificationTestCase):
    """Admins are created from the terminal and never confirm their email."""

    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_superuser(username='boss', email='boss@example.com', password=PASSWORD)
        self.client.force_login(self.admin)

    def test_account_page_has_no_confirmation_for_admins(self):
        response = self.client.get(reverse('account'))
        self.assertContains(response, 'data-regular-user="0"')
        self.assertNotContains(response, 'Send confirmation email')
        self.assertNotContains(response, '(not confirmed)')

    def test_verify_email_is_refused_for_admins(self):
        response = self.client.post(reverse('verify-email'))
        self.assertRedirects(response, reverse('account'))
        self.assertIn("Admin accounts don't need email confirmation.", messages_of(response))
        self.assertEqual(mail.outbox, [])

    def test_admin_logs_in_without_confirming(self):
        self.client.logout()
        response = self.client.post(reverse('login'), {'username': 'boss', 'password': PASSWORD})
        self.assertRedirects(response, '/admin/', fetch_redirect_response=False)

    def test_cleanup_never_deletes_admins(self):
        User.objects.filter(pk=self.admin.pk).update(date_joined=timezone.now() - timedelta(days=30))
        call_command('delete_unconfirmed_users', stdout=StringIO())
        self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())

    def test_unconfirmed_registration_promoted_to_admin_is_never_deleted(self):
        # registered through the site, never confirmed, then made staff/superuser in /admin
        self.client.logout()
        for kind in ('staff', 'superuser'):
            with self.subTest(kind=kind):
                cache.clear()
                self.register(username=f'promoted-{kind}', email=f'{kind}@example.com')
                User.objects.filter(username=f'promoted-{kind}').update(
                    is_staff=True, is_superuser=kind == 'superuser',
                    date_joined=timezone.now() - timedelta(days=30))
                promoted = User.objects.get(username=f'promoted-{kind}')
                self.assertFalse(verification.is_unconfirmed(promoted))
                call_command('delete_unconfirmed_users', stdout=StringIO())
                self.assertTrue(User.objects.filter(pk=promoted.pk).exists())
                # and a new registration with the same email doesn't replace it
                response = self.register(username=f'other-{kind}', email=f'{kind}@example.com')
                self.assertIn('Email already exists', messages_of(response))

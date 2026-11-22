from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import resolve, reverse

from users.views import privacy


class TestPrivacyPolicy(TestCase):

    def test_url_resolves(self):
        self.assertEqual(reverse('privacy'), '/privacy')
        self.assertEqual(resolve('/privacy').func, privacy)

    def test_public_without_login(self):
        # Google's consent screen links here, so anyone must be able to open it
        response = self.client.get(reverse('privacy'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/privacy.html')
        self.assertContains(response, '<h1>Privacy policy</h1>', html=True)

    def test_also_works_when_logged_in(self):
        User.objects.create_user(username='reader', password='testpassword')
        self.client.login(username='reader', password='testpassword')
        self.assertEqual(self.client.get(reverse('privacy')).status_code, 200)

    @override_settings(PRIVACY_CONTACT_EMAIL='privacy@example.com')
    def test_shows_contact_email(self):
        response = self.client.get(reverse('privacy'))
        self.assertContains(response, 'href="mailto:privacy@example.com"')

    def test_linked_from_footer(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, f'href="{reverse("privacy")}"')

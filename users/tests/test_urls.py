from django.test import SimpleTestCase
from django.urls import reverse, resolve
from users.views import index, register, login, logout, account, change_password
from django.contrib.auth import views as auth_views

'''
    Testing the urls in the users app
    reverse() is used to return the full url as a string
    resolve() is used to match the url and return the view function
    SimpleTestCase is used to test the urls
'''


class TestUrls(SimpleTestCase):

    def test_index_url_resolves(self):
        url = reverse('index')
        self.assertEqual(resolve(url).func, index)

    def test_register_url_resolves(self):
        url = reverse('register')
        self.assertEqual(resolve(url).func, register)

    def test_login_url_resolves(self):
        url = reverse('login')
        self.assertEqual(resolve(url).func, login)

    def test_logout_url_resolves(self):
        url = reverse('logout')
        self.assertEqual(resolve(url).func, logout)

    def test_account_url_resolves(self):
        url = reverse('account')
        self.assertEqual(resolve(url).func, account)

    def test_change_password_url_resolves(self):
        url = reverse('change-password')
        self.assertEqual(resolve(url).func, change_password)

    def test_reset_password_url_resolves(self):
        url = reverse('reset_password')
        self.assertEqual(resolve(url).func.view_class, auth_views.PasswordResetView)

    def test_reset_password_done_url_resolves(self):
        url = reverse('password_reset_done')
        self.assertEqual(resolve(url).func.view_class, auth_views.PasswordResetDoneView)

    def test_password_reset_confirm_url_resolves(self):
        url = reverse('password_reset_confirm', args=['uidb64', 'token'])
        self.assertEqual(resolve(url).func.view_class, auth_views.PasswordResetConfirmView)

    def test_password_reset_complete_url_resolves(self):
        url = reverse('password_reset_complete')
        self.assertEqual(resolve(url).func.view_class, auth_views.PasswordResetCompleteView)

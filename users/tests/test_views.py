from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

'''
    Testing the user view functions for a GET request and a POST request
    reverse() is used to returns the full URL path based on the url name
    Client() is used to simulate a user interacting with the website
    client.get() is used to send a GET request to the server
    client.post() is used to send a POST request to the server
'''


class TestViews(TestCase):

    # setup code that runs before each test
    def setUp(self):
        self.client = Client()
        '''create a test user to check the logout GET request, account GET request, 
            Login POST request and change password POST request
        '''
        self.user = User.objects.create_user(username='testuser', password='testpassword', email='testuser@email.com')
        # get the urls from the url names
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        self.logout_url = reverse('logout')
        self.account_url = reverse('account')
        self.change_password_url = reverse('change-password')
        self.reset_password_url = reverse('reset_password')
        self.reset_password_done_url = reverse('password_reset_done')
        self.reset_password_confirm_url = reverse('password_reset_confirm', args=['uidb64', 'token'])
        self.reset_password_complete_url = reverse('password_reset_complete')

    # tests for a GET request

    def test_register_GET(self):
        # send a GET request to the server for the register url
        response = self.client.get(self.register_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/register.html')

    def test_login_GET(self):
        # send a GET request to the server for the login url
        response = self.client.get(self.login_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/login.html')

    def test_logout_GET(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')

        # send a GET request to the server for the logout url
        response = self.client.get(self.logout_url)

        # 302 because it redirects to the home page
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, '/')

    def test_account_GET(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')

        # send a GET request to the server for the account url
        response = self.client.get(self.account_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/account.html')

    def test_change_password_GET(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')

        # send a GET request to the server for the change password url
        response = self.client.get(self.change_password_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/change-password.html')

    def test_reset_password_GET(self):
        # send a GET request to the server for the reset password url
        response = self.client.get(self.reset_password_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/reset_password.html')

    def test_reset_password_done_GET(self):
        # send a GET request to the server for the reset password done url
        response = self.client.get(self.reset_password_done_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/reset_password_done.html')

    def test_reset_password_confirm_GET(self):
        # send a GET request to the server for the reset password confirm url
        response = self.client.get(self.reset_password_confirm_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/password_reset_confirm.html')

    def test_reset_password_complete_GET(self):
        # send a GET request to the server for the reset password complete url
        response = self.client.get(self.reset_password_complete_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/password_reset_complete.html')

    # tests for a POST request

    def test_register_POST(self):
        # send a POST request to the server for the register url
        response = self.client.post(self.register_url, {
            'username': 'testuser1',
            'email': 'testuser1@example.com',
            'password': 'testpassword1'
        })

        # check if the user is redirected after registration
        self.assertEqual(response.status_code, 302)
        # check if the user is redirected to the "check your email" page
        self.assertEqual(response.url, reverse('confirm-email-sent'))
        # check if the user is created, inactive until the email is confirmed
        self.assertTrue(User.objects.filter(username='testuser1').exists())
        self.assertFalse(User.objects.get(username='testuser1').is_active)

    def test_register_POST_no_data(self):
        # send a POST request to the server for the register url
        response = self.client.post(self.register_url)

        # check if a template is rendered
        self.assertEqual(response.status_code, 200)
        # check if the register template is used
        self.assertTemplateUsed(response, 'users/register.html')

    def test_register_POST_username_exists(self):
        # send a POST request to the server for the register url
        response = self.client.post(self.register_url, {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'testpassword'
        })
        # check if the user is redirected
        self.assertEqual(response.status_code, 302)
        # check if the user is redirected to the register page
        self.assertEqual(response.url, self.register_url)

    def test_login_POST(self):
        # send a POST request to the server for the login url
        response = self.client.post(self.login_url, {
            'username': 'testuser',
            'password': 'testpassword'
        })
        # check if the user is redirected after login
        self.assertEqual(response.status_code, 302)
        # check if the user is redirected to the posts page
        self.assertEqual(response.url, '/posts')

    def test_login_POST_no_data(self):
        # send a POST request to the server for the login url
        response = self.client.post(self.login_url)
        # check if the user is redirected after login
        self.assertEqual(response.status_code, 200)
        # check if the user is redirected to the login page
        self.assertTemplateUsed(response, 'users/login.html')

    def test_login_POST_invalid(self):
        # send a POST request to the server for the login url
        response = self.client.post(self.login_url, {
            'username': 'testuser',
            'password': 'testpassword1'
        })
        # check if the user is redirected after login
        self.assertEqual(response.status_code, 302)
        # check if the user is redirected to the login page
        self.assertEqual(response.url, self.login_url)

    def test_login_POST_account_does_not_exist(self):
        # send a POST request to the server for the login url
        response = self.client.post(self.login_url, {
            'username': 'testuser1',
            'password': 'testpassword'
        })
        # check if the user is redirected after login
        self.assertEqual(response.status_code, 302)
        # check if the user is redirected to the register page
        self.assertEqual(response.url, self.register_url)

    def test_change_password_POST(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')

        # send a POST request to the server for the change password url
        response = self.client.post(self.change_password_url, {
            'old_password': 'testpassword',
            'new_password': 'user1234!',
            'confirm_password': 'user1234!'
        })

        # check if the user is redirected after changing the password
        self.assertEqual(response.status_code, 302)

        # check if the user is redirected to the account page
        self.assertEqual(response.url, self.account_url)

    def test_change_password_POST_no_data(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')

        # send a POST request to the server for the change password url
        response = self.client.post(self.change_password_url)

        # check if the user is redirected after changing the password
        self.assertEqual(response.status_code, 200)

        # check if the user is redirected to the change password page
        self.assertTemplateUsed(response, 'users/change-password.html')

    # check change password POST request with invalid data
    def test_change_password_POST_invalid(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')

        # send a POST request to the server for the change password url
        response = self.client.post(self.change_password_url, {
            'old_password': 'testpassword',
            'new_password': 'password',
            'confirm_password': 'password1'
        })

        # check if the user is redirected after changing the password
        self.assertEqual(response.status_code, 302)

        # check if the user is redirected to the change password page
        self.assertEqual(response.url, self.change_password_url)

    def test_register_POST_invalid_email(self):
        # send a POST request to the server for the register url
        response = self.client.post(self.register_url, {
            'username': 'testuser2',
            'email': 'testuser1example.com',
            'password': 'testpassword1'
        })

        # check if a template is rendered
        self.assertEqual(response.status_code, 200)
        # check if the register template is rendered
        self.assertTemplateUsed(response, 'users/register.html')

    def test_register_POST_valid_email(self):
        # send a POST request to the server for the register url
        response = self.client.post(self.register_url, {
            'username': 'testuser2',
            'email': 'testuser2@example.com',
            'password': 'testpassword1'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('confirm-email-sent'))
        self.assertTrue(User.objects.filter(username='testuser2').exists())
        self.assertTrue(User.objects.all().count(), 2)
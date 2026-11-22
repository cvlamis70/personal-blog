from django.test import TestCase, override_settings

MAIN = 'bloglet.example.com'
OTHER = 'bloglet-a1b2c3.example.com'
HOSTS = [MAIN, OTHER, 'testserver']


@override_settings(CANONICAL_HOST=MAIN, ALLOWED_HOSTS=HOSTS)
class TestCanonicalHost(TestCase):
    """Production answers on one domain, so Google sign-in and email links
    are always built from the address registered with Google."""

    def test_other_host_redirects_to_main_domain_keeping_the_path(self):
        response = self.client.get('/account?tab=1', HTTP_HOST=OTHER)
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response['Location'], f'https://{MAIN}/account?tab=1')

    def test_post_is_redirected_with_308_so_it_stays_a_post(self):
        response = self.client.post('/accounts/google/login/?process=connect', HTTP_HOST=OTHER)
        self.assertEqual(response.status_code, 308)
        self.assertEqual(response['Location'], f'https://{MAIN}/accounts/google/login/?process=connect')

    def test_main_domain_is_served_normally(self):
        response = self.client.get('/', HTTP_HOST=MAIN)
        self.assertEqual(response.status_code, 200)


@override_settings(CANONICAL_HOST='', ALLOWED_HOSTS=HOSTS)
class TestNoCanonicalHost(TestCase):

    def test_any_allowed_host_is_served_when_not_set(self):
        # local runs, Docker and Vercel preview deployments
        self.assertEqual(self.client.get('/', HTTP_HOST=OTHER).status_code, 200)

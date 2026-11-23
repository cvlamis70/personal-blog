from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.test import Client, TestCase
from django.urls import resolve, reverse

from blog.models import CommentOnPost, LikePost, Post
from users.views import delete_account


class TestDeleteAccount(TestCase):

    def setUp(self):
        self.url = reverse('delete-account')

        # the account being deleted, with a post, a like and a comment
        self.user = User.objects.create_user(username='leaving', email='leaving@example.com', password='testpassword')
        EmailAddress.objects.create(user=self.user, email='leaving@example.com', primary=True, verified=True)
        self.own_post = Post.objects.create(title='My post', content='Mine', creator='leaving')

        # someone who stays, with their own post
        self.other = User.objects.create_user(username='staying', password='testpassword')
        self.other_post = Post.objects.create(title='Their post', content='Theirs', creator='staying')

        # the leaving user's activity on the other user's post
        LikePost.objects.create(post=self.other_post, user=self.user)
        CommentOnPost.objects.create(post=self.other_post, author=self.user, content='Nice!')
        # the other user's activity on the leaving user's post
        LikePost.objects.create(post=self.own_post, user=self.other)
        CommentOnPost.objects.create(post=self.own_post, author=self.other, content='Great post')

    def test_url_resolves(self):
        self.assertEqual(self.url, '/account/delete')
        self.assertEqual(resolve(self.url).func, delete_account)

    def test_deletes_account_and_logs_out(self):
        self.client.login(username='leaving', password='testpassword')
        response = self.client.post(self.url)

        self.assertRedirects(response, reverse('index'))
        self.assertFalse(User.objects.filter(username='leaving').exists())
        self.assertNotIn('_auth_user_id', self.client.session)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Your account has been deleted.', messages)

    def test_deletes_posts_likes_comments_and_email(self):
        self.client.login(username='leaving', password='testpassword')
        self.client.post(self.url)

        # their own post, and everything others left on it
        self.assertFalse(Post.objects.filter(pk=self.own_post.pk).exists())
        self.assertFalse(LikePost.objects.filter(post_id=self.own_post.pk).exists())
        self.assertFalse(CommentOnPost.objects.filter(post_id=self.own_post.pk).exists())
        # what they left on other people's posts
        self.assertFalse(LikePost.objects.filter(user_id=self.user.pk).exists())
        self.assertFalse(CommentOnPost.objects.filter(author_id=self.user.pk).exists())
        # their email record
        self.assertFalse(EmailAddress.objects.filter(email='leaving@example.com').exists())

    def test_other_users_content_is_kept(self):
        self.client.login(username='leaving', password='testpassword')
        self.client.post(self.url)

        self.assertTrue(User.objects.filter(username='staying').exists())
        self.assertTrue(Post.objects.filter(pk=self.other_post.pk).exists())
        # only the leaving user's like and comment were removed from it
        self.assertEqual(self.other_post.likes.count(), 0)
        self.assertEqual(self.other_post.comments.count(), 0)

    def test_other_users_activity_elsewhere_is_kept(self):
        third_post = Post.objects.create(title='Third', content='Unrelated', creator='staying')
        LikePost.objects.create(post=third_post, user=self.other)
        CommentOnPost.objects.create(post=third_post, author=self.other, content='Still here')

        self.client.login(username='leaving', password='testpassword')
        self.client.post(self.url)

        self.assertEqual(third_post.likes.count(), 1)
        self.assertEqual(third_post.comments.count(), 1)

    def test_deletes_google_connection(self):
        SocialAccount.objects.create(user=self.user, provider='google', uid='1234567890')
        self.client.login(username='leaving', password='testpassword')
        self.client.post(self.url)

        self.assertFalse(SocialAccount.objects.filter(uid='1234567890').exists())

    def test_reusing_the_username_does_not_inherit_old_posts(self):
        # posts are linked by username, so a new "leaving" must start with nothing
        self.client.login(username='leaving', password='testpassword')
        self.client.post(self.url)

        User.objects.create_user(username='leaving', password='newpassword')
        self.assertFalse(Post.objects.filter(creator='leaving').exists())

    def test_get_is_not_allowed(self):
        # a link (GET) must never delete an account
        self.client.login(username='leaving', password='testpassword')
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 405)
        self.assertTrue(User.objects.filter(username='leaving').exists())

    def test_post_without_csrf_token_is_refused(self):
        client = Client(enforce_csrf_checks=True)
        client.login(username='leaving', password='testpassword')
        response = client.post(self.url)

        self.assertEqual(response.status_code, 403)
        self.assertTrue(User.objects.filter(username='leaving').exists())

    def test_logged_out_visitor_is_sent_to_login(self):
        response = self.client.post(self.url)

        self.assertRedirects(response, f"{reverse('login')}?next={self.url}", fetch_redirect_response=False)
        self.assertEqual(User.objects.count(), 2)

    def test_account_page_offers_deletion_to_regular_users(self):
        self.client.login(username='leaving', password='testpassword')
        response = self.client.get(reverse('account'))

        # the React island's URL, and the no-JS fallback form (with its CSRF token)
        self.assertContains(response, f'data-delete-account-url="{self.url}"')
        self.assertContains(response, f'<form method="POST" action="{self.url}"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_account_page_hides_deletion_from_admins(self):
        User.objects.create_superuser(username='boss', password='testpassword')
        self.client.login(username='boss', password='testpassword')
        response = self.client.get(reverse('account'))

        self.assertContains(response, 'data-regular-user="0"')
        self.assertNotContains(response, f'<form method="POST" action="{self.url}"')

    def test_privacy_policy_mentions_self_service_deletion(self):
        response = self.client.get(reverse('privacy'))
        self.assertContains(response, '<em>Delete account</em> on your Account page', html=False)

    def test_admins_cannot_delete_their_account_here(self):
        for flags in ({'is_superuser': True, 'is_staff': True}, {'is_staff': True}):
            with self.subTest(**flags):
                admin = User.objects.create_user(username='boss', password='testpassword', **flags)
                Post.objects.create(title='Admin post', content='Keep me', creator='boss')
                self.client.login(username='boss', password='testpassword')

                response = self.client.post(self.url)

                self.assertTemplateUsed(response, 'errors/403.html')
                self.assertTrue(User.objects.filter(pk=admin.pk).exists())
                self.assertTrue(Post.objects.filter(creator='boss').exists())
                self.client.logout()
                admin.delete()
                Post.objects.filter(creator='boss').delete()

"""Likes: any regular user can like any post (their own included), once."""
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from blog.models import LikePost, Post

PASSWORD = 'testpassword'


class LikeTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='author', password=PASSWORD)
        self.reader = User.objects.create_user(username='reader', password=PASSWORD)
        self.post = Post.objects.create(title='Hello', content='World', creator=self.author.username)
        self.like_url = reverse('toggle-like-post', args=[self.post.id])
        self.post_url = reverse('post', args=[self.post.id])

    def login(self, user):
        self.client.login(username=user.username, password=PASSWORD)

    def test_like_creates_one_like_and_redirects_to_post(self):
        self.login(self.reader)
        response = self.client.post(self.like_url)
        self.assertRedirects(response, self.post_url)
        self.assertTrue(LikePost.objects.filter(post=self.post, user=self.reader).exists())

    def test_second_click_unlikes(self):
        self.login(self.reader)
        self.client.post(self.like_url)
        self.client.post(self.like_url)
        self.assertFalse(LikePost.objects.exists())

    def test_user_can_like_own_post(self):
        self.login(self.author)
        self.client.post(self.like_url)
        self.assertTrue(LikePost.objects.filter(post=self.post, user=self.author).exists())

    def test_likes_from_two_users_are_counted(self):
        for user in (self.author, self.reader):
            self.login(user)
            self.client.post(self.like_url)
        response = self.client.get(self.post_url)
        self.assertEqual(response.context['likes_count'], 2)
        self.assertTrue(response.context['liked_by_user'])

    def test_database_rejects_duplicate_like(self):
        LikePost.objects.create(post=self.post, user=self.reader)
        with self.assertRaises(IntegrityError), transaction.atomic():
            LikePost.objects.create(post=self.post, user=self.reader)

    def test_get_is_not_allowed(self):
        self.login(self.reader)
        response = self.client.get(self.like_url)
        self.assertEqual(response.status_code, 405)
        self.assertFalse(LikePost.objects.exists())

    def test_anonymous_user_is_sent_to_login(self):
        response = self.client.post(self.like_url)
        self.assertRedirects(response, f"{reverse('login')}?next={self.like_url}", fetch_redirect_response=False)
        self.assertFalse(LikePost.objects.exists())

    def test_admin_cannot_like(self):
        User.objects.create_superuser(username='boss', email='boss@example.com', password=PASSWORD)
        self.client.login(username='boss', password=PASSWORD)
        response = self.client.post(self.like_url)
        self.assertTemplateUsed(response, 'errors/403.html')
        self.assertFalse(LikePost.objects.exists())

    def test_unknown_post_is_404(self):
        self.login(self.reader)
        response = self.client.post(reverse('toggle-like-post', args=[self.post.id + 1]))
        self.assertEqual(response.status_code, 404)

    def test_deleting_post_deletes_its_likes(self):
        LikePost.objects.create(post=self.post, user=self.reader)
        self.post.delete()
        self.assertFalse(LikePost.objects.exists())

    def test_deleting_user_deletes_their_likes(self):
        LikePost.objects.create(post=self.post, user=self.reader)
        self.reader.delete()
        self.assertFalse(LikePost.objects.exists())

    def test_str(self):
        like = LikePost.objects.create(post=self.post, user=self.reader)
        self.assertEqual(str(like), f'reader likes {self.post.id}')


class PostListCountTests(TestCase):
    """The post lists show like/comment counts and whether *you* liked each post."""

    def setUp(self):
        self.me = User.objects.create_user(username='me', password=PASSWORD)
        other = User.objects.create_user(username='other', password=PASSWORD)
        self.mine = Post.objects.create(title='Mine', content='x', creator='me')
        self.theirs = Post.objects.create(title='Theirs', content='x', creator='other')
        LikePost.objects.create(post=self.theirs, user=self.me)
        LikePost.objects.create(post=self.theirs, user=other)
        self.theirs.comments.create(author=other, content='first')
        self.theirs.comments.create(author=self.me, content='second')
        self.theirs.comments.create(author=self.me, content='third')
        self.client.login(username='me', password=PASSWORD)

    def test_posts_page_counts(self):
        response = self.client.get(reverse('posts'))
        posts = {p.title: p for p in response.context['posts']}
        # distinct=True: 2 likes x 3 comments must not multiply into 6
        self.assertEqual(posts['Theirs'].likes_count, 2)
        self.assertEqual(posts['Theirs'].comments_count, 3)
        self.assertTrue(posts['Theirs'].liked_by_user)
        self.assertEqual(posts['Mine'].likes_count, 0)
        self.assertFalse(posts['Mine'].liked_by_user)
        self.assertContains(response, 'data-like-count="2"')
        self.assertContains(response, 'data-comment-count="3"')

    def test_my_posts_page_only_lists_mine(self):
        response = self.client.get(reverse('my-posts'))
        self.assertEqual([p.title for p in response.context['posts']], ['Mine'])
        self.assertEqual(response.context['posts'][0].likes_count, 0)

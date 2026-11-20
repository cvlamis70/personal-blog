from django.test import TestCase
from blog.models import Post
from django.contrib.auth.models import User

'''
    Testing the Post model
'''


class TestModels(TestCase):
    def setUp(self):
        # create a user to be able to create a post
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword',
            email='testuser@email,com'
        )

    def test_post(self):
        # create a post
        post = Post.objects.create(
            title='Post Title',
            content='Post Content',
            creator=self.user.username
        )
        self.assertEqual(post.title, 'Post Title')
        self.assertEqual(post.content, 'Post Content')
        self.assertEqual(post.creator, self.user.username)
        self.assertEqual(str(post), 'Post Title from testuser')
        self.assertTrue(isinstance(post, Post))
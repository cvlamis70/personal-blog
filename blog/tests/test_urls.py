from django.test import SimpleTestCase
from django.urls import reverse, resolve
from blog.views import (posts, create_post, post, edit_post, delete_post, my_posts,
                        toggle_like_post, add_comment, edit_comment, delete_comment)

''' 
    Testing the urls of the blog app
    reverse function - gets the url of the page using its name
    resolve function - gets the view function of the page using its url
'''


class TestUrls(SimpleTestCase):

    def test_posts_url_resolves(self):
        # get the url of the posts page using its name
        # reversing the view name gives us the absolute url
        url = reverse('posts')
        self.assertEqual(resolve(url).func, posts)

    def test_create_post_url_resolves(self):
        # get the url of the create post page using its name
        # reversing the view name gives us the absolute url
        url = reverse('create-post')
        self.assertEqual(resolve(url).func, create_post)

    def test_post_url_resolves(self):
        # get the url of the post page using its name
        # reversing the view name gives us the absolute url
        url = reverse('post', args=[1])
        self.assertEqual(resolve(url).func, post)

    def test_edit_post_url_resolves(self):
        # get the url of the edit post page using its name
        # reversing the view name gives us the absolute url
        url = reverse('edit-post', args=[1])
        self.assertEqual(resolve(url).func, edit_post)

    def test_delete_post_url_resolves(self):
        # get the url of the delete post page using its name
        # reversing the view name gives us the absolute url
        url = reverse('delete-post', args=[1])
        self.assertEqual(resolve(url).func, delete_post)

    def test_my_posts_url_resolves(self):
        # get the url of the my-posts page using its name
        # reversing the view name gives us the absolute url
        url = reverse('my-posts')
        self.assertEqual(resolve(url).func, my_posts)

    def test_like_and_comment_urls_resolve(self):
        # likes and comments: (url name, args, view)
        cases = [
            ('toggle-like-post', [1], toggle_like_post),
            ('add-comment', [1], add_comment),
            ('edit-comment', [1, 2], edit_comment),
            ('delete-comment', [1, 2], delete_comment),
        ]
        for name, args, view in cases:
            with self.subTest(name=name):
                url = reverse(name, args=args)
                self.assertEqual(resolve(url).func, view)

    def test_comment_urls_pass_the_names_the_views_expect(self):
        # edit_comment(request, post_id, comment_id): a URL using <int:id> would crash the view
        for name in ('edit-comment', 'delete-comment'):
            with self.subTest(name=name):
                self.assertEqual(resolve(reverse(name, args=[1, 2])).kwargs, {'post_id': 1, 'comment_id': 2})

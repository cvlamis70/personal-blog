from django.test import SimpleTestCase
from django.urls import reverse, resolve
from blog.views import posts, create_post, post, edit_post, delete_post, my_posts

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

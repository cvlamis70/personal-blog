from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from blog.models import Post

'''
    Testing the views of the blog app for a GET request and a POST request
    reverse() is used to return the full URL path based on the url name
    Client() is used to simulate a user interacting with the website
    client.get() is used to send a GET request to the server
    client.post() is used to send a POST request to the server
'''


class TestViews(TestCase):
    # setting up the test
    def setUp(self):
        self.client = Client()
        '''
            create a test user to check the functionality of the blog data
        '''
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        '''
            create a test post to check the functionality of the blog data
        '''
        self.post = Post.objects.create(
            title='Test Post',
            content='Test Content',
            creator=self.user
        )
        # get the urls from the url names
        self.posts_url = reverse('posts')
        self.post_url = reverse('post', args=[self.post.id])
        self.create_post_url = reverse('create-post')
        self.edit_post_url = reverse('edit-post', args=[self.post.id])
        self.delete_post_url = reverse('delete-post', args=[self.post.id])
        self.my_posts_url = reverse('my-posts')

    def test_posts_GET(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # send a response to the server to GET the posts page
        response = self.client.get(self.posts_url)
        # check that a template is rendered
        self.assertEqual(response.status_code, 200)
        # check that the posts template is rendered
        self.assertTemplateUsed(response, 'blog/posts.html')

    def test_posts_GET_no_data(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # delete the post
        self.post.delete()
        # send a response to the server to GET the posts page
        response = self.client.get(self.posts_url)
        # check that a template is rendered
        self.assertEqual(response.status_code, 200)
        # check that the posts template is rendered
        self.assertTemplateUsed(response, 'blog/posts.html')

    def test_posts_GET_not_logged_in(self):
        # send a response to the server to GET the posts page
        response = self.client.get(self.posts_url)
        # check that a 302 error is returned
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the login page
        self.assertEqual(response.url, '/login?next=/posts')

    def test_post_GET(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # send a response to the server to GET the post page
        response = self.client.get(self.post_url)
        # check that a template is rendered
        self.assertEqual(response.status_code, 200)
        # check that the post template is rendered
        self.assertTemplateUsed(response, 'blog/post.html')

    def test_post_GET_not_exists(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        non_existent_post_id = 200
        # send a response to the server to GET the post page
        response = self.client.get(reverse('post', args=[non_existent_post_id]))
        # check that a 404 error is returned
        self.assertEqual(response.status_code, 404)
        # check that the custom error 404 template is rendered
        self.assertTemplateUsed(response, 'errors/404.html')

    def test_post_GET_not_logged_in(self):
        # send a response to the server to GET the post page
        response = self.client.get(self.post_url)
        # check that a 302 error is returned
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the login page
        self.assertEqual(response.url, reverse('login') + '?next=/post/' + str(self.post.id))

    def test_create_post_GET(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # send a response to the server to GET the create post page
        response = self.client.get(self.create_post_url)
        # check that a template is rendered
        self.assertEqual(response.status_code, 200)
        # check that the create post template is rendered
        self.assertTemplateUsed(response, 'blog/create-post.html')

    def test_create_post_GET_not_logged_in(self):
        # send a response to the server to GET the create post page
        response = self.client.get(self.create_post_url)
        # check that a 302 error is returned
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the login page
        self.assertEqual(response.url, reverse('login') + '?next=/create-post')

    def test_create_post_POST(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # send a response to the server to POST the create post page
        response = self.client.post(self.create_post_url, {
            'title': 'Test Post',
            'content': 'Test Content',
            'creator': self.user.username
        })
        # check that the user is redirected to the my posts page
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the my posts page
        self.assertRedirects(response, self.my_posts_url)

    def test_create_post_POST_no_data(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # send a response to the server to POST the create post page
        response = self.client.post(self.create_post_url)
        # check that a template is rendered
        self.assertEqual(response.status_code, 200)
        # check that the create post template is rendered
        self.assertTemplateUsed(response, 'blog/create-post.html')
        # check that the entries in the Post table are 1
        self.assertEqual(Post.objects.all().count(), 1)

    def test_edit_post_GET_not_logged_in(self):
        # send a response to the server to GET the edit post page
        response = self.client.get(self.edit_post_url)
        # check that a 302 error is returned
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the login page
        self.assertEqual(response.url, reverse('login') + '?next=/edit-post/' + str(self.post.id))

    def test_edit_GET_not_exists(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        non_existent_post_id = 200
        # send a response to the server to GET the edit post page
        response = self.client.get(reverse('edit-post', args=[non_existent_post_id]))
        # check that a 404 error is returned
        self.assertEqual(response.status_code, 404)
        # check that the custom error 404 template is rendered
        self.assertTemplateUsed(response, 'errors/404.html')

    def test_edit_post_POST(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # send a response to the server to POST the edit post page
        response = self.client.post(self.edit_post_url, {
            'title': 'Test Post Edited',
            'content': 'Test Content Edited',
            'creator': self.user.username
        })
        # check that the user is redirected to the my posts page
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the my posts page
        self.assertRedirects(response, self.my_posts_url)

    def test_delete_post_GET(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # send a response to the server to GET the delete post page
        response = self.client.get(self.delete_post_url)
        # check that the user is redirected to the my posts page
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the my posts page
        self.assertRedirects(response, self.my_posts_url)

    def test_delete_GET_not_exists(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        non_existent_post_id = 200
        # send a response to the server to GET the delete post page
        response = self.client.get(reverse('delete-post', args=[non_existent_post_id]))
        # check that a 404 error is returned
        self.assertEqual(response.status_code, 404)
        # check that the custom error 404 template is rendered
        self.assertTemplateUsed(response, 'errors/404.html')

    def test_delete_post_GET_not_logged_in(self):
        # send a response to the server to GET the delete post page
        response = self.client.get(self.delete_post_url)
        # check that the user is redirected
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the login page
        self.assertEqual(response.url, reverse('login') + '?next=/delete-post/' + str(self.post.id))

    def test_my_posts_GET(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # send a response to the server to GET the my posts page
        response = self.client.get(self.my_posts_url)
        # check that a template is rendered
        self.assertEqual(response.status_code, 200)
        # check that the my posts template is rendered
        self.assertTemplateUsed(response, 'blog/my-posts.html')

    def test_my_posts_GET_not_logged_in(self):
        # send a response to the server to GET the my posts page
        response = self.client.get(self.my_posts_url)
        # check that the user is redirected
        self.assertEqual(response.status_code, 302)
        # check that the user is redirected to the login page
        self.assertEqual(response.url, reverse('login') + '?next=/my-posts')

    def test_my_posts_GET_no_data(self):
        # login the user
        self.client.login(username='testuser', password='testpassword')
        # delete the post
        self.post.delete()
        # send a response to the server to GET the my posts page
        response = self.client.get(self.my_posts_url)
        # check that a template is rendered
        self.assertEqual(response.status_code, 200)
        # check that the my posts template is rendered
        self.assertTemplateUsed(response, 'blog/my-posts.html')
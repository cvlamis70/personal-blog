"""Comments: any regular user can comment; the author can edit; the author or the post's owner can delete."""
from datetime import timedelta
from importlib import import_module

from django.apps import apps
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from blog.models import CommentOnPost, LikePost, Post

PASSWORD = 'testpassword'


class CommentTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password=PASSWORD)
        self.commenter = User.objects.create_user(username='commenter', password=PASSWORD)
        self.stranger = User.objects.create_user(username='stranger', password=PASSWORD)
        self.post = Post.objects.create(title='Hello', content='World', creator=self.owner.username)
        self.comment_url = reverse('add-comment', args=[self.post.id])
        self.post_url = reverse('post', args=[self.post.id])
        self.comments_url = f'{self.post_url}#comments'

    def login(self, user):
        self.client.login(username=user.username, password=PASSWORD)

    def make_comment(self, author=None, content='Nice post'):
        return CommentOnPost.objects.create(post=self.post, author=author or self.commenter, content=content)

    def delete_url(self, comment):
        return reverse('delete-comment', args=[self.post.id, comment.id])

    # ---- adding ----

    def test_add_comment(self):
        self.login(self.commenter)
        response = self.client.post(self.comment_url, {'content': 'Nice post'})
        self.assertRedirects(response, self.comments_url)
        comment = CommentOnPost.objects.get()
        self.assertEqual((comment.post, comment.author, comment.content), (self.post, self.commenter, 'Nice post'))

    def test_owner_can_comment_on_own_post(self):
        self.login(self.owner)
        self.client.post(self.comment_url, {'content': 'Thanks for reading'})
        self.assertEqual(CommentOnPost.objects.get().author, self.owner)

    def test_invalid_comments_are_rejected(self):
        self.login(self.commenter)
        too_long = 'x' * (CommentOnPost.MAX_COMMENT_LENGTH + 1)
        for content in ('', '   \n  ', too_long):
            with self.subTest(length=len(content)):
                response = self.client.post(self.comment_url, {'content': content})
                self.assertRedirects(response, self.comments_url)
                messages = [m.message for m in response.wsgi_request._messages]
                self.assertIn('Your comment must be between 1 and 1000 characters.', messages)
        self.assertFalse(CommentOnPost.objects.exists())

    def test_max_length_comment_is_accepted(self):
        self.login(self.commenter)
        self.client.post(self.comment_url, {'content': 'x' * CommentOnPost.MAX_COMMENT_LENGTH})
        self.assertEqual(CommentOnPost.objects.count(), 1)

    def test_comment_on_unknown_post_is_404(self):
        self.login(self.commenter)
        response = self.client.post(reverse('add-comment', args=[self.post.id + 1]), {'content': 'hi'})
        self.assertEqual(response.status_code, 404)

    def test_get_is_not_allowed(self):
        self.login(self.commenter)
        self.assertEqual(self.client.get(self.comment_url).status_code, 405)
        comment = self.make_comment()
        self.assertEqual(self.client.get(self.delete_url(comment)).status_code, 405)
        self.assertTrue(CommentOnPost.objects.exists())

    def test_anonymous_user_is_sent_to_login(self):
        response = self.client.post(self.comment_url, {'content': 'hi'})
        self.assertRedirects(response, f"{reverse('login')}?next={self.comment_url}", fetch_redirect_response=False)
        self.assertFalse(CommentOnPost.objects.exists())

    def test_admin_cannot_comment_or_delete(self):
        comment = self.make_comment()
        User.objects.create_superuser(username='boss', email='boss@example.com', password=PASSWORD)
        self.client.login(username='boss', password=PASSWORD)
        self.assertTemplateUsed(self.client.post(self.comment_url, {'content': 'hi'}), 'errors/403.html')
        self.assertTemplateUsed(self.client.post(self.delete_url(comment)), 'errors/403.html')
        self.assertEqual(list(CommentOnPost.objects.all()), [comment])

    # ---- deleting ----

    def test_author_can_delete_own_comment(self):
        comment = self.make_comment()
        self.login(self.commenter)
        response = self.client.post(self.delete_url(comment))
        self.assertRedirects(response, self.comments_url)
        self.assertFalse(CommentOnPost.objects.exists())

    def test_post_owner_can_delete_others_comment(self):
        comment = self.make_comment()
        self.login(self.owner)
        self.client.post(self.delete_url(comment))
        self.assertFalse(CommentOnPost.objects.exists())

    def test_stranger_cannot_delete_comment(self):
        comment = self.make_comment()
        self.login(self.stranger)
        response = self.client.post(self.delete_url(comment))
        self.assertRedirects(response, self.comments_url)
        self.assertIn('You do not have permission to delete this comment!',
                      [m.message for m in response.wsgi_request._messages])
        self.assertTrue(CommentOnPost.objects.exists())

    def test_comment_id_must_belong_to_the_post_in_the_url(self):
        # owning *another* post doesn't let you delete comments through its URL
        my_post = Post.objects.create(title='Mine', content='x', creator=self.stranger.username)
        comment = self.make_comment()
        self.login(self.stranger)
        response = self.client.post(reverse('delete-comment', args=[my_post.id, comment.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(CommentOnPost.objects.exists())

    def test_deleting_post_deletes_its_comments(self):
        self.make_comment()
        self.post.delete()
        self.assertFalse(CommentOnPost.objects.exists())

    # ---- showing ----

    def test_post_page_lists_comments_oldest_first(self):
        first = self.make_comment(content='first')
        second = self.make_comment(author=self.stranger, content='second')
        self.login(self.stranger)
        response = self.client.get(self.post_url)
        self.assertEqual(list(response.context['comments']), [first, second])
        self.assertContains(response, 'data-comment-url="%s"' % self.comment_url)
        # only the stranger's own comment gets a delete button
        self.assertContains(response, 'data-can-delete="1"', count=1)
        self.assertContains(response, 'data-can-delete="0"', count=1)

    def test_post_owner_sees_delete_on_every_comment(self):
        self.make_comment(content='first')
        self.make_comment(author=self.stranger, content='second')
        self.login(self.owner)
        response = self.client.get(self.post_url)
        self.assertContains(response, 'data-can-delete="1"', count=2)

    def test_comment_html_is_escaped(self):
        self.make_comment(content='<script>alert(1)</script>')
        self.login(self.commenter)
        response = self.client.get(self.post_url)
        self.assertNotContains(response, '<script>alert(1)</script>')
        self.assertContains(response, '&lt;script&gt;')

    def test_str(self):
        comment = self.make_comment()
        self.assertEqual(str(comment), f'commenter commented on {self.post.id}')


class DeletePostCascadeTests(TestCase):
    """Deleting a post through the "Delete post" view removes its likes and comments, and nothing else."""

    def test_deleting_post_removes_its_likes_and_comments_only(self):
        owner = User.objects.create_user(username='owner', password=PASSWORD)
        reader = User.objects.create_user(username='reader', password=PASSWORD)
        doomed = Post.objects.create(title='Doomed', content='x', creator='owner')
        kept = Post.objects.create(title='Kept', content='x', creator='owner')
        for post in (doomed, kept):
            LikePost.objects.create(post=post, user=owner)
            LikePost.objects.create(post=post, user=reader)
            CommentOnPost.objects.create(post=post, author=reader, content='hi')
            CommentOnPost.objects.create(post=post, author=owner, content='thanks')

        self.client.login(username='owner', password=PASSWORD)
        self.client.post(reverse('delete-post', args=[doomed.id]))

        self.assertFalse(Post.objects.filter(pk=doomed.pk).exists())
        self.assertFalse(LikePost.objects.filter(post_id=doomed.pk).exists())
        self.assertFalse(CommentOnPost.objects.filter(post_id=doomed.pk).exists())
        # the other post and both users are untouched
        self.assertEqual(kept.likes.count(), 2)
        self.assertEqual(kept.comments.count(), 2)
        self.assertEqual(User.objects.count(), 2)


class EditCommentTests(TestCase):
    """Only a comment's author can edit it; the post owner can only delete."""

    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password=PASSWORD)
        self.commenter = User.objects.create_user(username='commenter', password=PASSWORD)
        self.stranger = User.objects.create_user(username='stranger', password=PASSWORD)
        self.post = Post.objects.create(title='Hello', content='World', creator=self.owner.username)
        self.comment = CommentOnPost.objects.create(post=self.post, author=self.commenter, content='First version')
        self.edit_url = reverse('edit-comment', args=[self.post.id, self.comment.id])
        self.post_url = reverse('post', args=[self.post.id])
        self.comments_url = f'{self.post_url}#comments'

    def login(self, user):
        self.client.login(username=user.username, password=PASSWORD)

    def messages(self, response):
        return [m.message for m in response.wsgi_request._messages]

    def backdate(self, minutes=5):
        """Make the comment look like it was written a while ago."""
        old = timezone.now() - timedelta(minutes=minutes)
        CommentOnPost.objects.filter(pk=self.comment.pk).update(created_at=old, updated_at=old)
        self.comment.refresh_from_db()

    def test_author_can_edit(self):
        self.backdate()
        self.login(self.commenter)
        response = self.client.post(self.edit_url, {'content': 'Second version\nwith two lines'})
        self.assertRedirects(response, self.comments_url)
        self.assertIn('Comment updated successfully!', self.messages(response))
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.content, 'Second version\nwith two lines')
        self.assertTrue(self.comment.edited)
        # editing doesn't move the comment or change who wrote it
        self.assertEqual((self.comment.post, self.comment.author), (self.post, self.commenter))

    def test_new_comment_is_not_marked_edited(self):
        self.assertFalse(self.comment.edited)

    def test_post_owner_and_stranger_cannot_edit(self):
        for user in (self.owner, self.stranger):
            with self.subTest(user=user.username):
                self.login(user)
                response = self.client.post(self.edit_url, {'content': 'Hijacked'})
                self.assertRedirects(response, self.comments_url)
                self.assertIn('You do not have permission to edit this comment!', self.messages(response))
                self.comment.refresh_from_db()
                self.assertEqual(self.comment.content, 'First version')

    def test_invalid_edits_keep_the_original(self):
        self.login(self.commenter)
        too_long = 'x' * (CommentOnPost.MAX_COMMENT_LENGTH + 1)
        for content in ('', '   \n  ', too_long):
            with self.subTest(length=len(content)):
                response = self.client.post(self.edit_url, {'content': content})
                self.assertRedirects(response, self.comments_url)
                # its own wording, so the front-end shows it on the comment being edited
                self.assertIn('Your edited comment must be between 1 and 1000 characters.', self.messages(response))
                self.comment.refresh_from_db()
                self.assertEqual(self.comment.content, 'First version')
                self.assertFalse(self.comment.edited)

    def test_comment_id_must_belong_to_the_post_in_the_url(self):
        other_post = Post.objects.create(title='Other', content='x', creator=self.commenter.username)
        self.login(self.commenter)
        response = self.client.post(reverse('edit-comment', args=[other_post.id, self.comment.id]), {'content': 'x'})
        self.assertEqual(response.status_code, 404)

    def test_get_is_not_allowed(self):
        self.login(self.commenter)
        self.assertEqual(self.client.get(self.edit_url).status_code, 405)

    def test_anonymous_user_is_sent_to_login(self):
        response = self.client.post(self.edit_url, {'content': 'x'})
        self.assertRedirects(response, f"{reverse('login')}?next={self.edit_url}", fetch_redirect_response=False)

    def test_admin_cannot_edit(self):
        User.objects.create_superuser(username='boss', email='boss@example.com', password=PASSWORD)
        self.client.login(username='boss', password=PASSWORD)
        self.assertTemplateUsed(self.client.post(self.edit_url, {'content': 'x'}), 'errors/403.html')
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.content, 'First version')

    # ---- what the post page tells the front-end ----

    def test_author_sees_edit_for_own_comment(self):
        self.login(self.commenter)
        response = self.client.get(self.post_url)
        self.assertContains(response, 'data-can-edit="1"', count=1)
        self.assertContains(response, f'data-edit-url="{self.edit_url}"')
        self.assertContains(response, 'data-edited="0"')

    def test_post_owner_can_delete_but_not_edit(self):
        self.login(self.owner)
        response = self.client.get(self.post_url)
        self.assertContains(response, 'data-can-edit="0"', count=1)
        self.assertContains(response, 'data-can-delete="1"', count=1)
        # no fallback edit form for someone else's comment
        self.assertNotContains(response, f'action="{self.edit_url}"')

    def test_page_marks_edited_comments(self):
        self.backdate()
        self.login(self.commenter)
        self.client.post(self.edit_url, {'content': 'Changed'})
        response = self.client.get(self.post_url)
        self.assertContains(response, 'data-edited="1"')
        self.assertContains(response, '(edited)')


class ResetUpdatedAtMigrationTests(TestCase):
    """0015 un-marks comments that 0014 made look edited."""

    def test_comments_written_before_editing_existed_are_not_edited(self):
        migration = import_module('blog.migrations.0015_reset_comment_updated_at')
        author = User.objects.create_user(username='a', password=PASSWORD)
        post = Post.objects.create(title='t', content='c', creator='a')
        comment = CommentOnPost.objects.create(post=post, author=author, content='old')
        # what 0014 did: updated_at = the moment the migration ran
        CommentOnPost.objects.filter(pk=comment.pk).update(
            created_at=timezone.now() - timedelta(days=3), updated_at=timezone.now())
        comment.refresh_from_db()
        self.assertTrue(comment.edited)

        migration.reset_updated_at(apps, None)

        comment.refresh_from_db()
        self.assertFalse(comment.edited)
        self.assertEqual(comment.updated_at, comment.created_at)

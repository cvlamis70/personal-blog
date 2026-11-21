from django.db import models
from django.conf import settings
#from datetime import datetime

# Create your models here.


class Post(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, blank=True)
    creator = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.title} from {self.creator}"


class LikePost(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # constraints - one like per user per post
        constraints = [
            models.UniqueConstraint(fields=['post', 'user'], name='unique_like_per_user')
        ]

    def __str__(self):
        return f"{self.user} likes {self.post_id}"


class CommentOnPost(models.Model):
    MAX_COMMENT_LENGTH = 1000 # in characters

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField(max_length=MAX_COMMENT_LENGTH)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # constraints - oldest comment appears first
        ordering = ['created_at']
        indexes = [models.Index(fields=['post', 'created_at'])]

    def __str__(self):
        return f"{self.author} commented on {self.post_id}"

    @property
    def edited(self):
        return (self.updated_at - self.created_at).total_seconds() > 1
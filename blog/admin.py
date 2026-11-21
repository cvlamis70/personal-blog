from django.contrib import admin
from .models import Post, LikePost, CommentOnPost

# Register your models here.

admin.site.register(Post)
admin.site.register(LikePost)
admin.site.register(CommentOnPost)

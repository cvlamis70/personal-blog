from django.urls import path
from . import views

urlpatterns = [
    path('posts', views.posts, name='posts'),
    path('create-post', views.create_post, name='create-post'),
    path('post/<int:id>', views.post, name='post'),
    path('post/<int:id>/like', views.toggle_like_post, name='toggle-like-post'),
    path('post/<int:id>/comment', views.add_comment, name='add-comment'),
    path('post/<int:post_id>/comment/<int:comment_id>/delete', views.delete_comment, name='delete-comment'),
    path('post/<int:post_id>/comment/<int:comment_id>/edit', views.edit_comment, name='edit-comment'),
    path('edit-post/<int:id>', views.edit_post, name='edit-post'),
    path('delete-post/<int:id>', views.delete_post, name='delete-post'),
    path('my-posts', views.my_posts, name='my-posts'),
]
from django.urls import path
from . import views

urlpatterns = [
    path('posts', views.posts, name='posts'),
    path('create-post', views.create_post, name='create-post'),
    path('post/<int:id>', views.post, name='post'),
    path('edit-post/<int:id>', views.edit_post, name='edit-post'),
    path('delete-post/<int:id>', views.delete_post, name='delete-post'),
    path('my-posts', views.my_posts, name='my-posts'),
]
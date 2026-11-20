from django.shortcuts import render, redirect
from .models import Post
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from blog.decorators import users_only
from django.shortcuts import get_object_or_404

# Create your views here.


@login_required(login_url='login')
@users_only
def posts(request):
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You need to login first!')
    #     return redirect('login')
    
    posts = Post.objects.all()
    return render(request, 'blog/posts.html', {'posts': posts})


@login_required(login_url='login')
@users_only
def post(request, id):
#     if not request.user.is_authenticated:
#         messages.info(request, 'You need to login first!')
#         return redirect('login')

    #post = Post.objects.get(pk=id)
    post = get_object_or_404(Post, pk=id)
    return render(request, 'blog/post.html', {'post': post})


@login_required(login_url='login')
@users_only
def create_post(request):
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You need to login first!')
    #     return redirect('login')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        if not title or not content:
            return render(request, 'blog/create-post.html')
        creator = request.user.username
        post = Post(title=title, content=content, creator=creator)
        post.save()
        messages.info(request, 'Post created successfully!')
        return redirect('my-posts')
    else:
        return render(request, 'blog/create-post.html')


@login_required(login_url='login')
@users_only
def delete_post (request, id):
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You need to login first!')
    #     return redirect('login')
    
    post = get_object_or_404(Post, pk=id)
    # check whether the post belongs to the user
    if post.creator != request.user.username:
        messages.info(request, 'You do not have permission to delete this post!')
        return redirect('my-posts')
    # delete the post from the database
    post.delete()
    messages.info(request, 'Post deleted successfully!')
    return redirect('my-posts')


@login_required(login_url='login')
@users_only
def edit_post(request, id):
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You need to login first!') 
    #     return redirect('login')
    
    post = get_object_or_404(Post, pk=id)

    # check whether the post belongs to the user
    if post.creator != request.user.username:
        messages.info(request, 'You do not have permission to edit this post!')
        return redirect('my-posts')

    if request.method == 'POST':
        post.title = request.POST.get('title')
        post.content = request.POST.get('content')
        post.save()
        messages.info(request, 'Post updated successfully!')
        return redirect('my-posts')
    else:
        return render(request, 'blog/edit-post.html', {'post': post})


@login_required(login_url='login')
@users_only
def my_posts(request):
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You need to login first!')
    #     return redirect('login')
    posts = Post.objects.filter(creator=request.user.username)
    return render(request, 'blog/my-posts.html', {'posts': posts})

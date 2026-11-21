from django.shortcuts import render, redirect
from django.urls import reverse
from .models import Post, LikePost, CommentOnPost
from .forms import CommentForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from blog.decorators import users_only
from django.shortcuts import get_object_or_404
from django.db.models import Count, Exists, OuterRef

# Create your views here.


@login_required(login_url='login')
@users_only
def posts(request):
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You need to login first!')
    #     return redirect('login')
    
    posts = Post.objects.all().annotate(
        likes_count=Count('likes', distinct=True),
        comments_count=Count('comments', distinct=True),
        liked_by_user=Exists(
            LikePost.objects.filter(post=OuterRef('pk'), user=request.user)
        )
    ).order_by('-created_at')
    return render(request, 'blog/posts.html', {'posts': posts})


@login_required(login_url='login')
@users_only
def post(request, id):
#     if not request.user.is_authenticated:
#         messages.info(request, 'You need to login first!')
#         return redirect('login')

    #post = Post.objects.get(pk=id)
    post = get_object_or_404(Post, pk=id)
    likes_count = post.likes.count()
    liked_by_user = post.likes.filter(user=request.user).exists()
    comments = post.comments.select_related('author')
    comment_form = CommentForm()
    comment_max_length = CommentOnPost.MAX_COMMENT_LENGTH
    return render(request, 'blog/post.html', {'post': post, 'likes_count': likes_count, 
                                              'liked_by_user': liked_by_user, 'comments': comments, 
                                              'comment_form': comment_form, 'comment_max_length': comment_max_length})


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
    posts = Post.objects.filter(creator=request.user.username).annotate(
        likes_count=Count('likes', distinct=True),
        comments_count=Count('comments', distinct=True),
        liked_by_user=Exists(
            LikePost.objects.filter(post=OuterRef('pk'), user=request.user)
        )
    ).order_by('-created_at')
    return render(request, 'blog/my-posts.html', {'posts': posts})


@login_required(login_url='login')
@users_only
@require_POST
def toggle_like_post(request, id):
    # get the post object
    post = get_object_or_404(Post, pk=id)
    # check if the user has already liked the post
    like, created = LikePost.objects.get_or_create(post=post, user=request.user)
    if not created:
        # user has already liked the post - second click removes the like
        like.delete()
        messages.info(request, 'You unliked the post!')
    else:
        messages.info(request, 'You liked the post!')
    return redirect('post', id=id)


@login_required(login_url='login')
@users_only
@require_POST
def add_comment(request, id):
    # get the post object
    post = get_object_or_404(Post, pk=id)
    # create a new comment
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        messages.info(request, 'Comment added successfully!')
    else:
        messages.info(request, f'Your comment must be between 1 and {CommentOnPost.MAX_COMMENT_LENGTH} characters.')

    return redirect(f"{reverse('post', args=[post.id])}#comments")


@login_required(login_url='login')
@users_only
@require_POST
def edit_comment(request, post_id, comment_id):
    # get the comment object
    comment = get_object_or_404(CommentOnPost.objects.select_related('post'), pk=comment_id, post_id=post_id)
    # go back to the post's comments, whoever edited it
    post_comments_url = f"{reverse('post', args=[post_id])}#comments"
    # check whether the comment belongs to the user
    if comment.author != request.user:
        messages.info(request, 'You do not have permission to edit this comment!')
        return redirect(post_comments_url)
    # process the edit form
    form = CommentForm(request.POST, instance=comment)
    if form.is_valid():
        form.save()
        messages.info(request, 'Comment updated successfully!')
    else:
        messages.info(request, f'Your edited comment must be between 1 and {CommentOnPost.MAX_COMMENT_LENGTH} characters.')

    return redirect(post_comments_url)


@login_required(login_url='login')
@users_only
@require_POST
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(CommentOnPost.objects.select_related('post'), pk=comment_id, post_id=post_id)
    # go back to the post's comments, whoever deleted it
    post_comments_url = f"{reverse('post', args=[post_id])}#comments"
    # the comment author or the post creator can delete the comment
    if comment.author != request.user and comment.post.creator != request.user.username:
        messages.info(request, 'You do not have permission to delete this comment!')
        return redirect(post_comments_url)
    comment.delete()
    messages.info(request, 'Comment deleted successfully!')
    return redirect(post_comments_url)


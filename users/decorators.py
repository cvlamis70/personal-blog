from django.shortcuts import redirect, render
from django.contrib import messages

# decorator to prevent authenticateed users from accessing a page (login and register pages)
# it redirects them to the index page

def unauthorised_users(view_func):
    def wrapper_func(request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, 'You are already logged in')
            return redirect('/')
        else:
            return view_func(request, *args, **kwargs)
    return wrapper_func

# decorator that allows only users to access a page (not superusers or staff)
def users_only(view_func):
    def wrapper_func(request, *args, **kwargs):
        if request.user.is_superuser or request.user.is_staff:
            return render(request, 'errors/403.html')
        else:
            return view_func(request, *args, **kwargs)
    return wrapper_func
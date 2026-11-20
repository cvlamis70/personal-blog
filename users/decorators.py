from django.shortcuts import redirect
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
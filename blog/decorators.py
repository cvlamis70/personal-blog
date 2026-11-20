from django.shortcuts import render

# decorator that allows only users to access a page (not superusers or staff)
def users_only(view_func):
    def wrapper_func(request, *args, **kwargs):
        if request.user.is_superuser or request.user.is_staff:
            return render(request, 'errors/403.html')
        else:
            return view_func(request, *args, **kwargs)
    return wrapper_func
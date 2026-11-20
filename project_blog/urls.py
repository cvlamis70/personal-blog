"""
URL configuration for project_blog project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('users.urls')),
    path('', include('blog.urls')),
    # "Continue with Google" (django-allauth). allauth's own login, logout and
    # connections pages are sent to the blog's pages, so only the Google flow
    # (/accounts/google/login/ and its callback) is served by allauth.
    path('accounts/login/', RedirectView.as_view(pattern_name='login', query_string=True)),
    path('accounts/logout/', RedirectView.as_view(pattern_name='logout')),
    path('accounts/3rdparty/', RedirectView.as_view(pattern_name='account')),
    path('accounts/', include('allauth.urls')),
]

# handler for error 404
handler404 = 'users.views.error_404_handler'

# handler for error 500
handler500 = 'users.views.error_500_handler'

# handler for error 400
handler400 = 'users.views.error_400_handler'

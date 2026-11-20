from django.shortcuts import render, redirect
from django.contrib.auth.models import User, auth
from django.contrib import messages
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from users.decorators import unauthorised_users
import re


def is_valid_email(email):
    """
    Simple email validation using regular expression.
    """
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_regex, email)


# Create your views here.

def index(request):
    return render(request, 'users/index.html')


@unauthorised_users
def register(request):
    # if request.user.is_authenticated:
    #     messages.info(request, 'You are already logged in')
    #     return redirect('/')
    
    if request.method == 'POST':
        # Handle the form submission
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        if not username or not email or not password:
            return render(request, 'users/register.html')

        if not is_valid_email(email):
            messages.info(request, 'Invalid email')
            return render(request, 'users/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.info(request, 'Username already exists')
            return redirect('register')
        elif User.objects.filter(email=email).exists():
            messages.info(request, 'Email already exists')
            return redirect('register')
        else:
            # validate the password
            try:
                validate_password(password)
            except ValidationError as e:
                for message in e.messages:
                    messages.info(request, message)
                return redirect('register')
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            return redirect('login')
    else:
        return render(request, 'users/register.html')


@unauthorised_users  
def login(request):
    # if request.user.is_authenticated:
    #     messages.info(request, 'You are already logged in')
    #     return redirect('/')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if not username or not password:
            return render(request, 'users/login.html')
        
        # check whether an account with that username exists
        try: 
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.info(request, 'An account with that username does not exist')
            return redirect('register')

        # authenticate the user
        user = auth.authenticate(username=username, password=password)

        # if the user credentials are correct, log the user in.
        if user is not None:
            auth.login(request, user)
            if user.is_superuser:
                return redirect('/admin/')
            else:
                return redirect('posts')
        else:
            messages.info(request, 'Invalid credentials')
            return redirect('login')
    else:
        return render(request, 'users/login.html')


@login_required(login_url='login')
def logout(request):   
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You are not logged in')
    #     return redirect('login')  
    
    auth.logout(request)
    return redirect('/')


@login_required(login_url='login')
def account(request):
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You are not logged in')
    #     return redirect('login')
    
    return render(request, 'users/account.html', {'user': request.user})


@login_required(login_url='login')
def change_password(request):
    # if not request.user.is_authenticated:
    #     messages.info(request, 'You are not logged in')
    #     return redirect('login')
    
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        if not old_password or not new_password or not confirm_password:
            return render(request, 'users/change-password.html')
        
        if not request.user.check_password(old_password):
            messages.info(request, 'Old password is incorrect')
            return redirect('change-password')
        elif new_password != confirm_password:
            messages.info(request, 'Passwords do not match')
            return redirect('change-password')
        elif old_password == new_password:
            messages.info(request, 'New password must not be the same as old password')
            return redirect('change-password')
        else:
            # validate the new password
            try:
                validate_password(new_password)
            except ValidationError as e:
                for message in e.messages:
                    messages.info(request, message)
                return redirect('change-password')
            
            request.user.set_password(new_password)
            request.user.save()
            messages.info(request, 'Password changed successfully')
            return redirect('account')
    else:
        return render(request, 'users/change-password.html')


# an error handler view function for error 404
def error_404_handler(request, exception):
    return render(request, 'errors/404.html', status=404)


# an error handler view function for error 500
def error_500_handler(request, *args, **argv):
    return render(request, 'errors/500.html', status=500)


# an error handler view function for error 400
def error_400_handler(request, exception):
    return render(request, 'errors/400.html', status=400)
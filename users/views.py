from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth.models import User, auth
from django.contrib import messages
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.views.decorators.http import require_POST
from users.decorators import unauthorised_users, users_only
from users import verification
from users.usernames import RESERVED_USERNAME_MESSAGE, is_reserved_username
from blog.models import Post
import logging
import re

logger = logging.getLogger(__name__)


def is_valid_email(email):
    """
    Simple email validation using regular expression.
    """
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_regex, email)


# Create your views here.

def index(request):
    return render(request, 'users/index.html')


def privacy(request):
    # Public page (also linked from Google's sign-in consent screen).
    return render(request, 'users/privacy.html', {
        'contact_email': settings.PRIVACY_CONTACT_EMAIL,
        'last_updated': settings.PRIVACY_POLICY_UPDATED,
    })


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
        
        # "admin" and look-alikes are reserved for accounts created by hand
        if is_reserved_username(username):
            messages.info(request, RESERVED_USERNAME_MESSAGE)
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.info(request, 'Username already exists')
            return redirect('register')
        # unconfirmed registrations don't reserve an email (see users/verification.py)
        elif verification.email_taken(email):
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
            # The account stays inactive until the emailed link is clicked, which
            # proves the person registering owns this email address.
            try:
                with transaction.atomic():
                    user = verification.create_unconfirmed_user(username, email, password)
                    verification.send_confirmation_email(request, user)
            except Exception:
                logger.exception('Could not send the confirmation email to a new user')
                messages.info(request, "We couldn't send the confirmation email. Please try again later.")
                return redirect('register')
            verification.resend_allowed(email)  # start the resend cooldown
            request.session['confirmation_email'] = email
            return redirect('confirm-email-sent')
    else:
        return render(request, 'users/register.html')


@unauthorised_users  
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if not username or not password:
            return render(request, 'users/login.html')
        
        # check whether an account with that username exists
        try: 
            existing = User.objects.get(username=username)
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
        # right password, but the email was never confirmed
        elif verification.is_unconfirmed(existing) and existing.check_password(password):
            messages.info(request, 'Please confirm your email address before logging in.')
            return redirect('login')
        else:
            messages.info(request, 'Invalid credentials')
            return redirect('login')
    else:
        return render(request, 'users/login.html')


@login_required(login_url='login')
def logout(request):   

    auth.logout(request)
    return redirect('/')


@login_required(login_url='login')
def account(request):
    
    return render(request, 'users/account.html', {
        'user': request.user,
        'email_verified': verification.is_email_verified(request.user),
        'google_connected': request.user.socialaccount_set.filter(provider='google').exists(),
    })


@login_required(login_url='login')
def change_password(request):

    # accounts created with "Continue with Google" have no password to change
    if not request.user.has_usable_password():
        messages.info(request, 'Your account uses Google sign-in, so it has no password to change.')
        return redirect('account')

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


# ---------- email confirmation (see users/verification.py) ----------

def confirm_email_sent(request):
    # the address is only known right after registering / resending
    return render(request, 'users/confirm_email_sent.html', {
        'email': request.session.pop('confirmation_email', ''),
    })


def confirm_email(request, uidb64, token):
    # GET only shows a "Confirm" button
    # the POST does the work, so email scanners that open links automatically can't confirm an account.
    user = verification.user_from_uidb64(uidb64)
    valid = user is not None and verification.confirmation_tokens.check_token(user, token)

    if request.method == 'POST' and valid:
        if not verification.confirm_email(user):
            messages.info(request, 'This email address is already confirmed on another account.')
            return redirect('index' if request.user.is_authenticated else 'login')
        if request.user.is_authenticated:
            messages.success(request, 'Your email address is confirmed.')
            return redirect('account' if request.user == user else 'index')
        messages.success(request, 'Your email address is confirmed. You can now log in.')
        return redirect('login')

    return render(request, 'users/confirm_email.html', {'validlink': valid})


def resend_confirmation(request):
    email_error = ''
    email = ''
    if request.method == 'POST':
        email = (request.POST.get('email') or '').strip()
        if not is_valid_email(email):
            email_error = 'Enter a valid email address.'
        else:
            # Same response whether or not the address has a pending account,
            # so the form can't be used to find out who registered.
            if verification.resend_allowed(email):
                for user in verification.unconfirmed_users_with_email(email):
                    try:
                        verification.send_confirmation_email(request, user)
                    except Exception:
                        logger.exception('Could not resend a confirmation email')
            request.session['confirmation_email'] = email
            return redirect('confirm-email-sent')
    return render(request, 'users/resend_confirmation.html', {'email': email, 'email_error': email_error})


@login_required(login_url='login')
@require_POST
def verify_email(request):
    # for accounts created before email confirmation existed
    user = request.user
    if user.is_superuser or user.is_staff:
        # admins are created from the terminal and never need to confirm
        messages.info(request, "Admin accounts don't need email confirmation.")
    elif not user.email:
        messages.info(request, 'Your account has no email address to confirm.')
    elif verification.is_email_verified(user):
        messages.info(request, 'Your email address is already confirmed.')
    elif not verification.resend_allowed(user.email):
        messages.info(request, 'A confirmation email was sent recently. Please wait a minute and try again.')
    else:
        try:
            verification.send_confirmation_email(request, user)
            messages.success(request, f'We sent a confirmation link to {user.email}.')
        except Exception:
            logger.exception('Could not send a confirmation email')
            messages.info(request, "We couldn't send the confirmation email. Please try again later.")
    return redirect('account')


@login_required(login_url='login')
@users_only
@require_POST
def delete_account(request):
    # get the user object
    user = request.user
    with transaction.atomic():
        # delete the user blog posts (because the Post model does not have a foreign key to the user model)
        # likes and comments use foreign keys to the user model, so they will be deleted automatically when the user is deleted
        Post.objects.filter(creator=user.username).delete()
        user.delete()
    auth.logout(request)
    messages.info(request, 'Your account has been deleted.')
    return redirect('index')


# an error handler view function for error 404
def error_404_handler(request, exception):
    return render(request, 'errors/404.html', status=404)


# an error handler view function for error 500
def error_500_handler(request, *args, **argv):
    return render(request, 'errors/500.html', status=500)


# an error handler view function for error 400
def error_400_handler(request, exception):
    return render(request, 'errors/400.html', status=400)
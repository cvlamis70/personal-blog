from allauth.socialaccount.forms import SignupForm
from django.contrib.auth.models import User

from users.usernames import RESERVED_USERNAME_MESSAGE, is_reserved_username


class GoogleSignupForm(SignupForm):
    """"
    Choose a username" step of a Google sign-up.

    Shown when the username made from the email is taken or reserved
    (users/adapters.py). 
    
    The email can't be changed since it is the address Google verified and so the username must be manually 
    chosen by the user in that case. 
    Usernames are checked by AccountAdapter.clean_username.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'email' in self.fields:
            # disabled fields ignore posted data and keep the initial value
            self.fields['email'].disabled = True
        self.fields['username'].help_text = 'Letters, digits and @ . + - _ only.'

    @property
    def suggestion_problem(self):
        """Why the suggested username couldn't be used (shown before the first submit)."""
        suggested = self.initial.get('username') or ''
        if is_reserved_username(suggested):
            return RESERVED_USERNAME_MESSAGE
        if User.objects.filter(username__iexact=suggested).exists():
            return f'The username "{suggested}" is already taken.'
        return ''

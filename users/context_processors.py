from django.conf import settings


def google_login(request):
    """Lets templates show the "Continue with Google" button only when it is configured."""
    return {'GOOGLE_LOGIN_ENABLED': getattr(settings, 'GOOGLE_LOGIN_ENABLED', False)}

from django.conf import settings
from django.http import HttpResponsePermanentRedirect
from django.http.response import HttpResponseRedirectBase


class HttpResponsePermanentRedirectKeepMethod(HttpResponseRedirectBase):
    # 308: like 301, but the browser repeats a POST as a POST
    status_code = 308


class CanonicalHostMiddleware:
    """
    Send every request to the one main domain (settings.CANONICAL_HOST).

    Each Vercel deployment can also be opened at its own long URL
    (e.g. personal-blog-a1b2c3-user.vercel.app). Anything that builds a full
    URL from the current address (Google sign-in's callback, confirmation and
    password-reset email links) would then use that address, and Google
    rejects callbacks it doesn't know (redirect_uri_mismatch). Login cookies
    are per-domain too. 
    
    Redirecting to one domain keeps all of that consistent.
    Does nothing when CANONICAL_HOST is empty (local runs, previews, Docker).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        canonical = getattr(settings, 'CANONICAL_HOST', '')
        if canonical and request.get_host() != canonical:
            url = f'https://{canonical}{request.get_full_path()}'
            if request.method in ('GET', 'HEAD'):
                return HttpResponsePermanentRedirect(url)
            return HttpResponsePermanentRedirectKeepMethod(url)
        return self.get_response(request)

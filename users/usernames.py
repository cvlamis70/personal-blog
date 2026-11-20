"""Usernames the public can't choose.

"admin" (in any form) is reserved: an account called e.g. "Admin_Team" could
pass itself off as the site's administrator. Admin accounts are created by hand
(``createsuperuser``, the Docker start-up, or /admin), which don't use these
checks, so they can still be named anything.

Checked when registering (users.views.register) and when a Google sign-up picks
a username (users.adapters).
"""
import re
import unicodedata

RESERVED_WORDS = ('admin',)
RESERVED_USERNAME_MESSAGE = 'This username isn\'t allowed. Please choose one that doesn\'t contain the word "admin".'

# Letters from other scripts (and "l") that look like the Latin letters of "admin".
# NFKC already turns fullwidth/stylised letters like "ａ" or "𝐚" into plain ones.
_LETTER_LOOKALIKES = str.maketrans({
    'а': 'a', 'α': 'a',            # Cyrillic а, Greek α
    'ԁ': 'd', 'ժ': 'd',
    'м': 'm',
    'l': 'i', 'і': 'i', 'ι': 'i', 'ı': 'i',
    'п': 'n', 'η': 'n', 'ո': 'n',
})
# Digits and symbols that can stand in for a letter ("4dm1n", "@dm!n"). The same
# characters can also be separators ("ad@min"), so both readings are checked.
_SYMBOL_LOOKALIKES = str.maketrans({'4': 'a', '@': 'a', '1': 'i', '!': 'i', '|': 'i'})


def _skeletons(text):
    """Reduce a username to the letters it looks like, in both readings.

    "Ad.M1n", "a_d_m_i_n", "A D M I N", "4dm!n", "ad@min", "aaddmmiinn",
    "adrnin" and "аdmin" (Cyrillic а) all give a skeleton containing "admin".
    """
    text = unicodedata.normalize('NFKC', text).casefold()
    # drop accents: "àdmín" -> "admin"
    text = ''.join(c for c in unicodedata.normalize('NFKD', text) if not unicodedata.combining(c))
    text = text.translate(_LETTER_LOOKALIKES)
    for reading in (text.translate(_SYMBOL_LOOKALIKES), text):
        reading = reading.replace('rn', 'm')        # "rn" reads as "m"
        reading = re.sub(r'[^a-z]', '', reading)    # separators: . _ - + @ digits ...
        yield re.sub(r'(.)\1+', r'\1', reading)     # "aadmmin" -> "admin"


def is_reserved_username(username):
    return any(word in skeleton for skeleton in _skeletons(username or '') for word in RESERVED_WORDS)

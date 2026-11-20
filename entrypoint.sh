#!/bin/sh

# Apply migrations before starting the Django application
python manage.py makemigrations

python manage.py migrate

# Remove registrations whose email was never confirmed (link expired)
python manage.py delete_unconfirmed_users

# Create the superuser from .env (passed in by docker-compose's env_file):
#   DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_EMAIL, DJANGO_SUPERUSER_PASSWORD
# Skipped if the username or password is missing, or if the user already exists.
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    echo "Ensuring superuser '$DJANGO_SUPERUSER_USERNAME' exists..."
    python manage.py shell -c '
import os
from django.contrib.auth.models import User

username = os.environ["DJANGO_SUPERUSER_USERNAME"]
if User.objects.filter(username=username).exists():
    print(f"Superuser {username!r} already exists, leaving it unchanged.")
else:
    User.objects.create_superuser(
        username=username,
        email=os.environ.get("DJANGO_SUPERUSER_EMAIL", ""),
        password=os.environ["DJANGO_SUPERUSER_PASSWORD"],
    )
    print(f"Superuser {username!r} created.")
'
else
    echo "DJANGO_SUPERUSER_USERNAME / DJANGO_SUPERUSER_PASSWORD not set in .env, skipping superuser creation."
fi

echo "Running tests for users and blog app ..."
python manage.py test

# Start the Django application
echo "Starting Django application..."

# Start the Django application
exec "$@"

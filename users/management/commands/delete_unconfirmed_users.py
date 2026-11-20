from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand

from users.verification import delete_stale_unconfirmed_users


class Command(BaseCommand):
    help = (
        'Delete registrations whose email was never confirmed. By default only '
        'those older than the confirmation-link lifetime (PASSWORD_RESET_TIMEOUT, 3 days). '
        'Accounts deactivated by an admin and accounts created before email '
        'confirmation existed are never touched.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--days', type=float,
            default=settings.PASSWORD_RESET_TIMEOUT / 86400,
            help='Only delete registrations older than this many days.',
        )

    def handle(self, *args, **options):
        deleted = delete_stale_unconfirmed_users(timedelta(days=options['days']))
        self.stdout.write(f'Deleted {deleted} unconfirmed registration(s).')

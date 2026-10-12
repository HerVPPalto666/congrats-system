from django.core.management.base import BaseCommand

from mailer.services import send_due_dispatches


class Command(BaseCommand):
    help = "Send pending email dispatches scheduled for today"

    def handle(self, *args, **options):
        count = send_due_dispatches()
        self.stdout.write(f"Sent {count} due dispatch(es).")

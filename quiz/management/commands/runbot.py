"""Django management command to initialize Django and run the Telegram bot."""

import django
from django.core.management.base import BaseCommand

from main import main as run_telegram_bot


class Command(BaseCommand):
    """Set up Django ORM and start Telegram bot polling."""

    help = "Run the physics preparation Telegram bot."

    def handle(self, *args, **options) -> None:
        django.setup()
        run_telegram_bot()

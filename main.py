"""Main entry point for initializing Django ORM and running the Telegram bot."""

import logging
import os

import django
from django.apps import apps


def _ensure_django() -> None:
    """Initialize standalone Django ORM if it has not been set up yet."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    if not apps.ready:
        django.setup()


_ensure_django()

from telegram import Update  # noqa: E402
from telegram.ext import Application  # noqa: E402

from handlers import register_handlers  # noqa: E402
from loader import build_application  # noqa: E402
from middlewares import register_middlewares  # noqa: E402
from utils.misc.logging import setup_logging  # noqa: E402
from utils.notify_admins import on_startup_notify  # noqa: E402
from utils.set_bot_commands import set_default_commands  # noqa: E402

logger = logging.getLogger(__name__)


async def _on_startup(application: Application) -> None:
    """Configure bot commands and notify admins after Application initializes."""
    await set_default_commands(application.bot)
    await on_startup_notify(application.bot)


def main() -> None:
    """Start console logging, build Application, and begin polling."""
    setup_logging()
    application = build_application(post_init=_on_startup)

    register_middlewares(application)
    register_handlers(application)

    logger.info("Starting physics exam preparation bot polling...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

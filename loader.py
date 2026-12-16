"""Application builder and token validation for python-telegram-bot v20+."""

import sys
from collections.abc import Callable
from telegram.ext import Application

from data.config import BOT_TOKEN


def build_application(post_init: Callable | None = None) -> Application:
    """Validate BOT_TOKEN and construct the async Telegram Application."""
    if not BOT_TOKEN:
        print(
            "Error: BOT_TOKEN environment variable is not set. "
            "See .env_simple.txt and set BOT_TOKEN before running the bot.",
            file=sys.stderr,
        )
        sys.exit(1)

    builder = Application.builder().token(BOT_TOKEN)
    if post_init is not None:
        builder = builder.post_init(post_init)
    return builder.build()

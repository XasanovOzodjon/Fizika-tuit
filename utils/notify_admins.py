"""Startup notification helper for bot administrators."""

import logging
from telegram import Bot
from telegram.error import TelegramError

from data.config import ADMIN_IDS

logger = logging.getLogger(__name__)


async def on_startup_notify(bot: Bot) -> None:
    """Notify configured admins when the bot starts polling."""
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(chat_id=admin_id, text="🤖 Fizika bot ishga tushdi!")
        except TelegramError as exc:
            logger.warning("Could not notify admin %s on startup: %s", admin_id, exc)

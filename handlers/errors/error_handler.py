"""Global error handler for python-telegram-bot v20+."""

import logging
from telegram import Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from utils import texts

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log full traceback and notify the user with a safe Uzbek error message."""
    logger.error("Unhandled exception while processing update %r", update, exc_info=context.error)

    if isinstance(update, Update) and update.effective_chat is not None:
        try:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=texts.ERROR_GENERIC_TEXT,
            )
        except TelegramError as exc:
            logger.warning("Failed to send error notification to user: %s", exc)
        except Exception as exc:
            logger.warning("Unexpected error while notifying user of failure: %s", exc)

"""Fallback handler for non-command messages when no problem is active."""

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, MessageHandler, filters

from keyboards.inline import main_menu_keyboard
from utils import texts


async def send_menu_hint(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Prompt the user to pick an action from the main menu."""
    if update.message is None:
        return
    await update.message.reply_text(
        text=texts.HINT_USE_MENU_TEXT,
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu_keyboard(),
    )


def register_handlers(application) -> None:
    """Register fallback handler for unsupported/unexpected non-text updates."""
    application.add_handler(
        MessageHandler(~filters.TEXT & ~filters.COMMAND, send_menu_hint)
    )

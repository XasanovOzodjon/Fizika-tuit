"""Handler for the /help command."""

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import CommandHandler, ContextTypes

from keyboards.inline import home_keyboard
from utils import texts


async def bot_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Reply with Uzbek instructions for using the bot."""
    if update.message is None:
        return
    await update.message.reply_text(
        text=texts.HELP_TEXT,
        parse_mode=ParseMode.HTML,
        reply_markup=home_keyboard(),
    )


def register_handlers(application) -> None:
    """Register /help command handler."""
    application.add_handler(CommandHandler("help", bot_help))

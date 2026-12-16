"""Handlers for /start, main menu navigation, and inline help."""

import html
from telegram import Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from data.config import ADMIN_IDS
from keyboards.inline import home_keyboard, main_menu_keyboard
from states import clear_exam_state, clear_practice_state
from utils import texts
from utils.db_api.queries import get_or_create_bot_user


async def _edit_or_send(
    update: Update,
    text: str,
    reply_markup,
) -> None:
    """Edit the callback message if possible, otherwise send a new message."""
    query = update.callback_query
    if query is None:
        return
    await query.answer()
    if query.message is not None and query.message.photo:
        try:
            await query.message.delete()
        except TelegramError:
            pass
    else:
        try:
            await query.edit_message_text(
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=reply_markup,
            )
            return
        except BadRequest:
            pass
    if update.effective_chat:
        await query.get_bot().send_message(
            chat_id=update.effective_chat.id,
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup,
        )


async def bot_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Register user on /start and show the main menu."""
    user = update.effective_user
    if user is None or update.message is None:
        return

    await get_or_create_bot_user(
        telegram_id=user.id,
        first_name=user.first_name or "",
        username=user.username or "",
        is_admin=user.id in ADMIN_IDS,
    )
    clear_practice_state(context.user_data)
    clear_exam_state(context.user_data)

    safe_name = html.escape(user.first_name or "talaba")
    await update.message.reply_text(
        text=texts.WELCOME_TEXT.format(name=safe_name),
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu_keyboard(),
    )


async def menu_home_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Return to the main menu from any inline screen."""
    clear_practice_state(context.user_data)
    clear_exam_state(context.user_data)
    await _edit_or_send(update, texts.MAIN_MENU_TEXT, main_menu_keyboard())


async def menu_help_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the help guide from the main menu."""
    await _edit_or_send(update, texts.HELP_TEXT, home_keyboard())


def register_handlers(application) -> None:
    """Register /start and main menu navigation handlers."""
    application.add_handler(CommandHandler("start", bot_start))
    application.add_handler(CallbackQueryHandler(menu_home_callback, pattern=r"^m:home$"))
    application.add_handler(CallbackQueryHandler(menu_help_callback, pattern=r"^m:help$"))

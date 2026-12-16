"""Handlers for user statistics (/stats command and menu button)."""

from telegram import Update
from telegram.constants import ParseMode
from telegram.error import BadRequest
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from keyboards.inline import home_keyboard
from utils.db_api.queries import get_user_stats_data
from utils.stats import format_user_stats


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /stats command."""
    user = update.effective_user
    if user is None or update.message is None:
        return

    stats = await get_user_stats_data(user.id)
    await update.message.reply_text(
        text=format_user_stats(stats),
        parse_mode=ParseMode.HTML,
        reply_markup=home_keyboard(),
    )


async def stats_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle 'Mening statistikam' inline button."""
    query = update.callback_query
    user = update.effective_user
    if query is None or user is None:
        return

    await query.answer()
    stats = await get_user_stats_data(user.id)
    text = format_user_stats(stats)
    try:
        await query.edit_message_text(
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=home_keyboard(),
        )
    except BadRequest:
        if update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=home_keyboard(),
            )


def register_handlers(application) -> None:
    """Register statistics command and callback handlers."""
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CallbackQueryHandler(stats_callback, pattern=r"^m:stats$"))

"""Middleware-equivalent pre-handler that registers BotUser on every update."""

from telegram import Update
from telegram.ext import ContextTypes

from data.config import ADMIN_IDS
from utils.db_api.queries import get_or_create_bot_user


async def register_user_middleware(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Ensure every interacting non-bot Telegram user is stored in BotUser."""
    user = update.effective_user
    if user is None or user.is_bot:
        return

    await get_or_create_bot_user(
        telegram_id=user.id,
        first_name=user.first_name or "",
        username=user.username or "",
        is_admin=user.id in ADMIN_IDS,
    )

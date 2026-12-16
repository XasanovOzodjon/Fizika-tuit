"""Register default Telegram slash commands in the bot menu."""

import logging
from telegram import Bot, BotCommand
from telegram.error import TelegramError

logger = logging.getLogger(__name__)


async def set_default_commands(bot: Bot) -> None:
    """Publish Uzbek command descriptions via Telegram setMyCommands."""
    commands = [
        BotCommand("start", "Bosh menyu va ro'yxatdan o'tish"),
        BotCommand("exam", "Sessiya bileti (imtihon simulyatori)"),
        BotCommand("mistakes", "Xatolar ustida ishlash"),
        BotCommand("formulas", "Asosiy formulalar konspekti"),
        BotCommand("stats", "Mening statistikam"),
        BotCommand("help", "Botdan foydalanish bo'yicha yordam"),
    ]
    try:
        await bot.set_my_commands(commands)
    except TelegramError as exc:
        logger.warning("Failed to set bot commands: %s", exc)

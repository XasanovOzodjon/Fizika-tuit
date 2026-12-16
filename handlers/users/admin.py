"""Admin-only command handlers (/admin_stats and /broadcast)."""

import asyncio
import logging
from telegram import Update
from telegram.constants import ParseMode
from telegram.error import Forbidden, RetryAfter, TelegramError
from telegram.ext import CommandHandler, ContextTypes

from filters import is_admin_filter
from utils import texts
from utils.db_api.queries import get_admin_stats_data, get_all_user_telegram_ids
from utils.stats import format_admin_stats

logger = logging.getLogger(__name__)


async def admin_stats_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Show total users, total attempts, and 7-day active users to admins."""
    if update.message is None:
        return
    stats = await get_admin_stats_data()
    await update.message.reply_text(
        text=format_admin_stats(stats),
        parse_mode=ParseMode.HTML,
    )


async def broadcast_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Broadcast a message to all registered BotUser records."""
    if update.message is None or not update.message.text:
        return

    broadcast_text = update.message.text.partition(" ")[2].strip()
    if not broadcast_text:
        await update.message.reply_text(
            text=texts.ADMIN_BROADCAST_USAGE,
            parse_mode=ParseMode.HTML,
        )
        return

    user_ids = await get_all_user_telegram_ids()
    sent = 0
    failed = 0

    for uid in user_ids:
        try:
            await context.bot.send_message(chat_id=uid, text=broadcast_text)
            sent += 1
        except RetryAfter as exc:
            delay = float(exc.retry_after) + 0.5
            logger.warning("Flood limit hit during broadcast; sleeping %.1fs", delay)
            await asyncio.sleep(delay)
            try:
                await context.bot.send_message(chat_id=uid, text=broadcast_text)
                sent += 1
            except (Forbidden, TelegramError) as retry_exc:
                logger.warning("Broadcast retry failed for %s: %s", uid, retry_exc)
                failed += 1
        except Forbidden:
            logger.info("User %s blocked the bot; skipping in broadcast.", uid)
            failed += 1
        except TelegramError as exc:
            logger.warning("Broadcast failed for %s: %s", uid, exc)
            failed += 1
        except Exception as exc:
            logger.exception("Unexpected broadcast error for %s: %s", uid, exc)
            failed += 1

        await asyncio.sleep(0.05)

    await update.message.reply_text(
        text=(
            "📢 <b>Xabar yuborish yakunlandi</b>\n\n"
            f"• Yuborildi: <b>{sent}</b>\n"
            f"• Yetkazilmadi (bloklangan/xato): <b>{failed}</b>"
        ),
        parse_mode=ParseMode.HTML,
    )


def register_handlers(application) -> None:
    """Register admin commands protected by is_admin_filter."""
    application.add_handler(
        CommandHandler("admin_stats", admin_stats_command, filters=is_admin_filter)
    )
    application.add_handler(
        CommandHandler("broadcast", broadcast_command, filters=is_admin_filter)
    )

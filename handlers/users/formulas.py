"""Formula and law reference handlers (/formulas) with styled image cards & HTML."""

import logging
from telegram import InputMediaPhoto, Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from keyboards.inline import formula_detail_keyboard, formula_topics_keyboard
from utils import texts
from utils.db_api.queries import get_topic_by_slug
from utils.formulas_data import FORMULA_TOPICS, FORMULA_TOPICS_BY_SLUG

logger = logging.getLogger(__name__)


async def _show_formulas_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Display the 4 physics sections available in the formulas reference."""
    topics_list = [(t.slug, f"{t.emoji} {t.title}") for t in FORMULA_TOPICS]
    markup = formula_topics_keyboard(topics_list)

    query = update.callback_query
    if query is not None:
        await query.answer()
        if query.message is not None and query.message.photo:
            try:
                await query.message.delete()
            except TelegramError:
                pass
        else:
            try:
                await query.edit_message_text(
                    text=texts.FORMULAS_MENU_TEXT,
                    parse_mode=ParseMode.HTML,
                    reply_markup=markup,
                )
                return
            except BadRequest:
                pass

    if update.effective_chat is not None:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=texts.FORMULAS_MENU_TEXT,
            parse_mode=ParseMode.HTML,
            reply_markup=markup,
        )


async def formulas_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /formulas slash command."""
    await _show_formulas_menu(update, context)


async def formulas_menu_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle '📖 Asosiy formulalar' button (m:formulas)."""
    await _show_formulas_menu(update, context)


async def formula_page_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Send or update a styled formula card image + decorated HTML caption."""
    query = update.callback_query
    if query is None or not query.data:
        return

    parts = query.data.split(":")
    if len(parts) != 4:
        await query.answer()
        return

    slug = parts[2]
    try:
        page_idx = int(parts[3])
    except ValueError:
        await query.answer()
        return

    topic = FORMULA_TOPICS_BY_SLUG.get(slug)
    if topic is None or not (0 <= page_idx < len(topic.pages)):
        await query.answer()
        return

    await query.answer()
    page = topic.pages[page_idx]
    db_topic = await get_topic_by_slug(slug)
    practice_topic_id = db_topic.id if db_topic is not None else None
    markup = formula_detail_keyboard(
        slug=slug,
        page_idx=page_idx,
        page_titles=[p.title for p in topic.pages],
        practice_topic_id=practice_topic_id,
    )

    img_path = page.image_path
    if img_path.is_file():
        is_photo_msg = bool(query.message and query.message.photo)
        try:
            with img_path.open("rb") as fh:
                if is_photo_msg:
                    await query.edit_message_media(
                        media=InputMediaPhoto(
                            media=fh,
                            caption=page.caption_html,
                            parse_mode=ParseMode.HTML,
                        ),
                        reply_markup=markup,
                    )
                    return

                if query.message is not None:
                    try:
                        await query.message.delete()
                    except TelegramError:
                        pass

                if update.effective_chat is not None:
                    await context.bot.send_photo(
                        chat_id=update.effective_chat.id,
                        photo=fh,
                        caption=page.caption_html,
                        parse_mode=ParseMode.HTML,
                        reply_markup=markup,
                    )
                    return
        except TelegramError as exc:
            logger.warning("Failed to send/edit formula image %s: %s", img_path, exc)

    # Graceful text fallback if image is missing or Telegram rejects media edit.
    fallback_text = f"{topic.emoji} <b>{topic.title}</b>\n\n{page.body_html}"
    try:
        await query.edit_message_text(
            text=fallback_text,
            parse_mode=ParseMode.HTML,
            reply_markup=markup,
        )
    except BadRequest:
        if update.effective_chat is not None:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=fallback_text,
                parse_mode=ParseMode.HTML,
                reply_markup=markup,
            )


def register_handlers(application) -> None:
    """Register /formulas command and inline formula callbacks."""
    application.add_handler(CommandHandler("formulas", formulas_command))
    application.add_handler(
        CallbackQueryHandler(formulas_menu_callback, pattern=r"^m:formulas$")
    )
    application.add_handler(
        CallbackQueryHandler(formula_page_callback, pattern=r"^f:t:[a-z0-9-]+:\d+$")
    )

"""Practice mode handlers: topic selection, problem display, and answer checking."""

import html
import logging
from telegram import Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError
from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from handlers.users.exam import handle_exam_text_answer
from handlers.users.fallback import send_menu_hint
from keyboards.inline import (
    home_keyboard,
    practice_after_answer_keyboard,
    practice_problem_keyboard,
    practice_topics_keyboard,
)
from states import (
    UserState,
    clear_exam_state,
    clear_practice_state,
    get_user_state,
    mark_practice_answered,
    set_practice_problem,
)
from utils import texts
from utils.answer_checker import check_numeric_answer, check_text_answer
from utils.db_api.queries import (
    ProblemDTO,
    get_active_topics_with_counts,
    get_choice_for_problem,
    get_problem_dto,
    pick_mistake_problem,
    pick_practice_problem,
    record_attempt,
)

logger = logging.getLogger(__name__)


def _next_callback_for(user_data: dict, topic_id: int) -> str | None:
    """Return 'p:next:mistakes' when in mistake-review mode, else None (topic default)."""
    if user_data.get("practice_mode") == "mistakes":
        return "p:next:mistakes"
    return None


def _format_problem_text(
    problem: ProblemDTO,
    mistake_count: int | None = None,
) -> str:
    """Format a practice problem message in Uzbek with HTML."""
    lines: list[str] = []
    if mistake_count is not None:
        lines.append(f"❌ <b>Xatolar ustida ishlash</b> (Qolgan: {mistake_count} ta)")
    lines.extend(
        [
            f"📘 <b>{html.escape(problem.topic_name)}</b> | {texts.difficulty_label(problem.difficulty)}",
            "",
            html.escape(problem.text),
            "",
        ]
    )
    if problem.answer_type == "choice":
        lines.append("🔘 <i>Quyidagi variantlardan birini tanlang:</i>")
    elif problem.answer_type == "numeric":
        unit_hint = f" (birlik: <b>{html.escape(problem.unit)}</b>)" if problem.unit else ""
        lines.append(f"✍️ <i>Javobingizni son ko'rinishida yuboring{unit_hint}:</i>")
    else:
        lines.append("✍️ <i>Javobingizni matn ko'rinishida yuboring:</i>")
    return "\n".join(lines)


def _format_solution_block(problem: ProblemDTO) -> str:
    """Format expected answer and step-by-step solution."""
    expected = problem.correct_answer
    if problem.answer_type == "choice":
        correct_choice = next((c for c in problem.choices if c.is_correct), None)
        if correct_choice:
            expected = f"{correct_choice.label}) {correct_choice.text}"
    elif problem.unit:
        expected = f"{expected} {problem.unit}"

    parts = [f"📌 <b>To'g'ri javob:</b> <code>{html.escape(expected)}</code>"]
    if problem.solution:
        parts.append(f"\n💡 <b>Yechim:</b>\n{html.escape(problem.solution)}")
    return "\n".join(parts)


async def _send_problem_to_chat(
    chat_id: int,
    problem: ProblemDTO,
    context: ContextTypes.DEFAULT_TYPE,
    mistake_count: int | None = None,
) -> None:
    """Send problem (optionally with image_url) and inline controls."""
    body = _format_problem_text(problem, mistake_count=mistake_count)
    markup = practice_problem_keyboard(
        problem,
        topic_id=problem.topic_id,
        next_callback=_next_callback_for(context.user_data, problem.topic_id),
    )

    if problem.image_url:
        try:
            if len(body) <= 1024:
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=problem.image_url,
                    caption=body,
                    parse_mode=ParseMode.HTML,
                    reply_markup=markup,
                )
                return
            await context.bot.send_photo(chat_id=chat_id, photo=problem.image_url)
        except TelegramError as exc:
            logger.warning("Failed to send problem image %s: %s", problem.image_url, exc)

    await context.bot.send_message(
        chat_id=chat_id,
        text=body,
        parse_mode=ParseMode.HTML,
        reply_markup=markup,
    )


async def practice_menu_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Show available topics when the user selects practice mode."""
    query = update.callback_query
    if query is None:
        return
    await query.answer()
    clear_practice_state(context.user_data)
    clear_exam_state(context.user_data)

    topics = await get_active_topics_with_counts()
    if not topics:
        text = texts.NO_TOPICS_TEXT
        markup = home_keyboard()
    else:
        text = texts.CHOOSE_PRACTICE_TOPIC_TEXT
        markup = practice_topics_keyboard(topics)

    try:
        await query.edit_message_text(
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=markup,
        )
    except BadRequest:
        if update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=markup,
            )


async def _dispatch_next_problem(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    topic_id: int,
) -> None:
    """Pick and send the next practice problem for the selected topic."""
    user = update.effective_user
    chat = update.effective_chat
    if user is None or chat is None:
        return

    clear_exam_state(context.user_data)
    prev_problem_id = context.user_data.get("current_problem_id")
    problem = await pick_practice_problem(
        topic_id=topic_id,
        telegram_id=user.id,
        exclude_problem_id=prev_problem_id,
    )
    if problem is None:
        clear_practice_state(context.user_data)
        await context.bot.send_message(
            chat_id=chat.id,
            text=texts.NO_PROBLEMS_IN_TOPIC_TEXT,
            parse_mode=ParseMode.HTML,
            reply_markup=home_keyboard(),
        )
        return

    expects_text = problem.answer_type in ("numeric", "text")
    set_practice_problem(
        context.user_data,
        topic_id=topic_id,
        problem_id=problem.id,
        expects_text_input=expects_text,
        practice_mode="topic",
    )
    await _send_problem_to_chat(chat.id, problem, context)


async def _dispatch_next_mistake(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Pick and send the next unresolved mistake problem for the user."""
    user = update.effective_user
    chat = update.effective_chat
    if user is None or chat is None:
        return

    clear_exam_state(context.user_data)
    prev_problem_id = (
        context.user_data.get("current_problem_id")
        if context.user_data.get("practice_mode") == "mistakes"
        else None
    )
    problem, total_mistakes = await pick_mistake_problem(
        telegram_id=user.id,
        exclude_problem_id=prev_problem_id,
    )
    if problem is None:
        clear_practice_state(context.user_data)
        await context.bot.send_message(
            chat_id=chat.id,
            text=texts.NO_MISTAKES_TEXT,
            parse_mode=ParseMode.HTML,
            reply_markup=home_keyboard(),
        )
        return

    expects_text = problem.answer_type in ("numeric", "text")
    set_practice_problem(
        context.user_data,
        topic_id=problem.topic_id,
        problem_id=problem.id,
        expects_text_input=expects_text,
        practice_mode="mistakes",
    )
    await _send_problem_to_chat(
        chat.id,
        problem,
        context,
        mistake_count=total_mistakes,
    )


async def mistakes_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /mistakes slash command."""
    await _dispatch_next_mistake(update, context)


async def mistakes_menu_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle '❌ Xatolar ustida ishlash' button (m:mistakes)."""
    if update.callback_query is not None:
        await update.callback_query.answer()
    await _dispatch_next_mistake(update, context)


async def next_mistake_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle '⏭ Keyingi' inside mistake-review mode (p:next:mistakes)."""
    if update.callback_query is not None:
        await update.callback_query.answer()
    await _dispatch_next_mistake(update, context)


async def topic_selected_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle tapping a topic button (t:<topic_id>)."""
    query = update.callback_query
    if query is None or not query.data:
        return
    await query.answer()

    try:
        topic_id = int(query.data.split(":", 1)[1])
    except (IndexError, ValueError):
        return

    await _dispatch_next_problem(update, context, topic_id)


async def next_problem_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle 'Keyingi' button (p:next:<topic_id>)."""
    query = update.callback_query
    if query is None or not query.data:
        return
    await query.answer()

    try:
        topic_id = int(query.data.split(":", 2)[2])
    except (IndexError, ValueError):
        return

    await _dispatch_next_problem(update, context, topic_id)


async def show_solution_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle 'Yechimni ko'rish' button (p:sol:<problem_id>)."""
    query = update.callback_query
    if query is None or not query.data or update.effective_chat is None:
        return

    try:
        problem_id = int(query.data.split(":", 2)[2])
    except (IndexError, ValueError):
        await query.answer()
        return

    if (
        context.user_data.get("current_problem_id") != problem_id
        or context.user_data.get("current_problem_answered", False)
    ):
        await query.answer(texts.STALE_BUTTON_TEXT, show_alert=True)
        return

    problem = await get_problem_dto(problem_id)
    if problem is None:
        await query.answer(texts.STALE_BUTTON_TEXT, show_alert=True)
        return

    await query.answer()
    mark_practice_answered(context.user_data)

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=_format_solution_block(problem),
        parse_mode=ParseMode.HTML,
        reply_markup=practice_after_answer_keyboard(
            problem.topic_id,
            next_callback=_next_callback_for(context.user_data, problem.topic_id),
        ),
    )


async def choice_answer_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle choice button tap (a:<problem_id>:<choice_id>)."""
    query = update.callback_query
    user = update.effective_user
    if query is None or not query.data or user is None or update.effective_chat is None:
        return

    parts = query.data.split(":")
    if len(parts) != 3:
        await query.answer()
        return
    try:
        problem_id = int(parts[1])
        choice_id = int(parts[2])
    except ValueError:
        await query.answer()
        return

    if (
        context.user_data.get("current_problem_id") != problem_id
        or context.user_data.get("current_problem_answered", False)
    ):
        await query.answer(texts.STALE_BUTTON_TEXT, show_alert=True)
        return

    problem = await get_problem_dto(problem_id)
    choice = await get_choice_for_problem(problem_id, choice_id)
    if problem is None or choice is None:
        await query.answer(texts.STALE_BUTTON_TEXT, show_alert=True)
        return

    await query.answer()
    is_correct = choice.is_correct
    await record_attempt(
        telegram_id=user.id,
        problem_id=problem.id,
        given_answer=choice.label,
        is_correct=is_correct,
    )
    mark_practice_answered(context.user_data)

    header = (
        f"✅ <b>To'g'ri!</b> ({html.escape(choice.label)})"
        if is_correct
        else f"❌ <b>Noto'g'ri!</b> Sizning javobingiz: {html.escape(choice.label)}"
    )
    reply_text = f"{header}\n\n{_format_solution_block(problem)}"
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=reply_text,
        parse_mode=ParseMode.HTML,
        reply_markup=practice_after_answer_keyboard(
            problem.topic_id,
            next_callback=_next_callback_for(context.user_data, problem.topic_id),
        ),
    )


async def handle_text_answer(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Check numeric/text answers for exam or practice, else show menu hint."""
    user = update.effective_user
    message = update.message
    if user is None or message is None or not message.text:
        return

    state = get_user_state(context.user_data)
    if state == UserState.WAITING_EXAM_ANSWER:
        handled = await handle_exam_text_answer(update, context)
        if handled:
            return
        await send_menu_hint(update, context)
        return

    problem_id = context.user_data.get("current_problem_id")
    already_answered = context.user_data.get("current_problem_answered", False)

    if (
        state != UserState.WAITING_PRACTICE_ANSWER
        or not problem_id
        or already_answered
    ):
        await send_menu_hint(update, context)
        return

    problem = await get_problem_dto(int(problem_id))
    if problem is None or problem.answer_type not in ("numeric", "text"):
        clear_practice_state(context.user_data)
        await send_menu_hint(update, context)
        return

    user_input = message.text.strip()
    if problem.answer_type == "numeric":
        is_correct, _ = check_numeric_answer(
            given=user_input,
            expected=problem.correct_answer,
            tolerance=problem.numeric_tolerance,
            unit=problem.unit,
        )
    else:
        is_correct = check_text_answer(
            given=user_input,
            expected=problem.correct_answer,
        )

    await record_attempt(
        telegram_id=user.id,
        problem_id=problem.id,
        given_answer=user_input,
        is_correct=is_correct,
    )
    mark_practice_answered(context.user_data)

    header = (
        "✅ <b>To'g'ri javob!</b>"
        if is_correct
        else f"❌ <b>Noto'g'ri javob.</b> Sizning javobingiz: <code>{html.escape(user_input)}</code>"
    )
    reply_text = f"{header}\n\n{_format_solution_block(problem)}"
    await message.reply_text(
        text=reply_text,
        parse_mode=ParseMode.HTML,
        reply_markup=practice_after_answer_keyboard(
            problem.topic_id,
            next_callback=_next_callback_for(context.user_data, problem.topic_id),
        ),
    )


def register_handlers(application) -> None:
    """Register practice mode, mistake review callbacks, and answer handler."""
    application.add_handler(CommandHandler("mistakes", mistakes_command))
    application.add_handler(
        CallbackQueryHandler(practice_menu_callback, pattern=r"^m:practice$")
    )
    application.add_handler(
        CallbackQueryHandler(mistakes_menu_callback, pattern=r"^m:mistakes$")
    )
    application.add_handler(
        CallbackQueryHandler(next_mistake_callback, pattern=r"^p:next:mistakes$")
    )
    application.add_handler(
        CallbackQueryHandler(topic_selected_callback, pattern=r"^t:\d+$")
    )
    application.add_handler(
        CallbackQueryHandler(next_problem_callback, pattern=r"^p:next:\d+$")
    )
    application.add_handler(
        CallbackQueryHandler(show_solution_callback, pattern=r"^p:sol:\d+$")
    )
    application.add_handler(
        CallbackQueryHandler(choice_answer_callback, pattern=r"^a:\d+:\d+$")
    )
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_answer)
    )

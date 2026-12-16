"""Quiz mode handlers using Telegram's native quiz polls and PollAnswerHandler."""

import html
import logging
from typing import Any

from telegram import Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError
from telegram.ext import CallbackQueryHandler, ContextTypes, PollAnswerHandler

from keyboards.inline import (
    home_keyboard,
    main_menu_keyboard,
    quiz_active_keyboard,
    quiz_finished_keyboard,
    quiz_length_keyboard,
    quiz_topics_keyboard,
)
from states import (
    clear_exam_state,
    clear_practice_state,
    get_active_quiz,
    remove_active_quiz,
    set_active_quiz,
)
from utils import texts
from utils.db_api.queries import (
    get_active_topics_for_quiz,
    get_problem_dto,
    get_topic_by_id,
    pick_quiz_problem_ids,
    record_attempt,
)

logger = logging.getLogger(__name__)

_MAX_POLL_QUESTION = 300
_MAX_POLL_OPTION = 100
_MAX_POLL_EXPLANATION = 200


def _truncate(value: str, limit: int) -> str:
    """Truncate text cleanly to Telegram's hard character limit."""
    value = value.strip()
    if len(value) <= limit:
        return value
    return value[: max(1, limit - 3)].rstrip() + "..."


async def _edit_or_send(update: Update, text: str, reply_markup) -> None:
    """Edit callback message or send a fresh one if editing is unsupported."""
    query = update.callback_query
    if query is None:
        return
    try:
        await query.edit_message_text(
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup,
        )
    except BadRequest:
        if update.effective_chat:
            await query.get_bot().send_message(
                chat_id=update.effective_chat.id,
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=reply_markup,
            )


async def quiz_menu_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Entry point for quiz mode: check active quiz, then choose topic or mixed."""
    query = update.callback_query
    user = update.effective_user
    if query is None or user is None:
        return
    await query.answer()
    clear_practice_state(context.user_data)
    clear_exam_state(context.user_data)

    if get_active_quiz(context.bot_data, user.id) is not None:
        await _edit_or_send(update, texts.ACTIVE_QUIZ_EXISTS_TEXT, quiz_active_keyboard())
        return

    topics = await get_active_topics_for_quiz()
    if not topics:
        await _edit_or_send(update, texts.NO_QUIZ_PROBLEMS_TEXT, home_keyboard())
        return

    await _edit_or_send(
        update,
        texts.CHOOSE_QUIZ_TOPIC_TEXT,
        quiz_topics_keyboard(topics),
    )


async def quiz_topic_selected_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle selecting a topic (q:t:<id>) or 'Aralash' (q:mix)."""
    query = update.callback_query
    user = update.effective_user
    if query is None or not query.data or user is None:
        return
    await query.answer()

    if get_active_quiz(context.bot_data, user.id) is not None:
        await _edit_or_send(update, texts.ACTIVE_QUIZ_EXISTS_TEXT, quiz_active_keyboard())
        return

    if query.data == "q:mix":
        topic_key = "mix"
        topic_name = texts.BTN_MIXED
    else:
        try:
            topic_id = int(query.data.split(":", 2)[2])
        except (IndexError, ValueError):
            return
        topic = await get_topic_by_id(topic_id)
        if topic is None:
            await _edit_or_send(update, texts.NO_QUIZ_PROBLEMS_TEXT, home_keyboard())
            return
        topic_key = str(topic.id)
        topic_name = topic.name

    await _edit_or_send(
        update,
        texts.CHOOSE_QUIZ_LENGTH_TEXT.format(topic_name=html.escape(topic_name)),
        quiz_length_keyboard(topic_key),
    )


async def _send_next_quiz_poll(
    context: ContextTypes.DEFAULT_TYPE,
    session: dict[str, Any],
) -> None:
    """Send the current quiz question as a Telegram quiz poll, enforcing all limits."""
    chat_id: int = session["chat_id"]
    user_id: int = session["user_id"]
    problem_ids: list[int] = session["problem_ids"]
    idx: int = session["current_index"]
    total = len(problem_ids)

    while idx < total:
        problem = await get_problem_dto(problem_ids[idx])
        if problem and 2 <= len(problem.choices) <= 10:
            choices = problem.choices[:10]
            correct_idx = next(
                (i for i, c in enumerate(choices) if c.is_correct),
                None,
            )
            if correct_idx is not None:
                break
        idx += 1
        session["current_index"] = idx
    else:
        await _finish_quiz(context, session)
        return

    full_question = f"[{idx + 1}/{total}] {problem.text}".strip()
    question_too_long = len(full_question) > _MAX_POLL_QUESTION
    option_too_long = any(len(c.text.strip()) > _MAX_POLL_OPTION for c in choices)

    if problem.image_url:
        try:
            await context.bot.send_photo(chat_id=chat_id, photo=problem.image_url)
        except TelegramError as exc:
            logger.warning("Failed to send quiz problem image %s: %s", problem.image_url, exc)

    # If question or any option exceeds Telegram poll bounds, send full text beforehand.
    if question_too_long or option_too_long:
        pre_lines = [f"❓ <b>Savol {idx + 1}/{total}:</b>", html.escape(problem.text)]
        if option_too_long:
            pre_lines.append("")
            for c in choices:
                pre_lines.append(f"<b>{html.escape(c.label)})</b> {html.escape(c.text)}")
        await context.bot.send_message(
            chat_id=chat_id,
            text="\n".join(pre_lines),
            parse_mode=ParseMode.HTML,
        )

    poll_question = _truncate(full_question, _MAX_POLL_QUESTION)
    poll_options = [
        _truncate(f"{c.label}) {c.text}", _MAX_POLL_OPTION) or c.label
        for c in choices
    ]

    solution = problem.solution.strip()
    long_solution: str | None = None
    poll_explanation: str | None = None
    if solution:
        if len(solution) <= _MAX_POLL_EXPLANATION:
            poll_explanation = solution
        else:
            poll_explanation = "Batafsil yechim javobdan so'ng yuboriladi."
            long_solution = solution

    poll_message = await context.bot.send_poll(
        chat_id=chat_id,
        question=poll_question,
        options=poll_options,
        type="quiz",
        correct_option_id=correct_idx,
        explanation=poll_explanation,
        is_anonymous=False,
    )

    poll_id = poll_message.poll.id
    session["current_poll_id"] = poll_id
    polls_map = context.bot_data.setdefault("quiz_polls", {})
    polls_map[poll_id] = {
        "user_id": user_id,
        "problem_id": problem.id,
        "correct_option_id": correct_idx,
        "choice_labels": [c.label for c in choices],
        "long_solution": long_solution,
    }


async def _finish_quiz(
    context: ContextTypes.DEFAULT_TYPE,
    session: dict[str, Any],
) -> None:
    """Finalize the quiz session and send the score summary in Uzbek."""
    user_id = session["user_id"]
    chat_id = session["chat_id"]
    total = len(session["problem_ids"])
    score = session["score"]
    remove_active_quiz(context.bot_data, user_id)

    percentage = (score / total) * 100 if total > 0 else 0.0
    rating = texts.quiz_rating_message(percentage)
    summary = (
        "🏁 <b>Test yakunlandi!</b>\n\n"
        f"• Natija: <b>{score} / {total}</b>\n"
        f"• Foiz: <b>{percentage:.1f}%</b>\n\n"
        f"{rating}"
    )
    await context.bot.send_message(
        chat_id=chat_id,
        text=summary,
        parse_mode=ParseMode.HTML,
        reply_markup=quiz_finished_keyboard(),
    )


async def quiz_length_selected_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Start a quiz session with 5, 10, or 20 questions (q:len:<topic_key>:<count>)."""
    query = update.callback_query
    user = update.effective_user
    chat = update.effective_chat
    if query is None or not query.data or user is None or chat is None:
        return
    await query.answer()

    if get_active_quiz(context.bot_data, user.id) is not None:
        await _edit_or_send(update, texts.ACTIVE_QUIZ_EXISTS_TEXT, quiz_active_keyboard())
        return

    parts = query.data.split(":")
    if len(parts) != 4:
        return

    topic_key = parts[2]
    try:
        requested_count = int(parts[3])
    except ValueError:
        return
    if requested_count not in (5, 10, 20):
        return

    topic_id: int | None = None
    if topic_key != "mix":
        try:
            topic_id = int(topic_key)
        except ValueError:
            return

    problem_ids = await pick_quiz_problem_ids(topic_id=topic_id, count=requested_count)
    if not problem_ids:
        await _edit_or_send(update, texts.NO_QUIZ_PROBLEMS_TEXT, home_keyboard())
        return

    start_msg = f"📝 Test boshlandi! Jami savollar: <b>{len(problem_ids)}</b>."
    if len(problem_ids) < requested_count:
        start_msg = (
            f"ℹ️ Tanlangan bo'limda hozircha <b>{len(problem_ids)}</b> ta test savoli mavjud.\n"
            f"Test {len(problem_ids)} ta savol bilan boshlanmoqda."
        )
    await _edit_or_send(update, start_msg, None)

    session: dict[str, Any] = {
        "user_id": user.id,
        "chat_id": chat.id,
        "problem_ids": problem_ids,
        "current_index": 0,
        "score": 0,
        "current_poll_id": None,
    }
    set_active_quiz(context.bot_data, user.id, session)
    await _send_next_quiz_poll(context, session)


async def quiz_cancel_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Allow the user to cancel an active quiz session."""
    query = update.callback_query
    user = update.effective_user
    if query is None or user is None:
        return
    await query.answer()

    remove_active_quiz(context.bot_data, user.id)
    await _edit_or_send(update, texts.QUIZ_CANCELLED_TEXT, main_menu_keyboard())


async def handle_quiz_poll_answer(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Process a user's answer to a Telegram quiz poll and advance the quiz."""
    poll_answer = update.poll_answer
    if poll_answer is None or not poll_answer.option_ids:
        return

    polls_map = context.bot_data.get("quiz_polls", {})
    poll_meta = polls_map.pop(poll_answer.poll_id, None)
    if poll_meta is None:
        return

    user_id = poll_meta["user_id"]
    if poll_answer.user is None or poll_answer.user.id != user_id:
        # Put back if somehow another user voted in a shared context.
        polls_map[poll_answer.poll_id] = poll_meta
        return

    session = get_active_quiz(context.bot_data, user_id)
    if session is None:
        return

    chosen_idx = poll_answer.option_ids[0]
    is_correct = chosen_idx == poll_meta["correct_option_id"]
    labels: list[str] = poll_meta["choice_labels"]
    given_label = labels[chosen_idx] if 0 <= chosen_idx < len(labels) else str(chosen_idx)

    await record_attempt(
        telegram_id=user_id,
        problem_id=poll_meta["problem_id"],
        given_answer=given_label,
        is_correct=is_correct,
    )

    if is_correct:
        session["score"] += 1

    long_solution = poll_meta.get("long_solution")
    if long_solution:
        await context.bot.send_message(
            chat_id=session["chat_id"],
            text=f"💡 <b>Yechim:</b>\n{html.escape(long_solution)}",
            parse_mode=ParseMode.HTML,
        )

    session["current_index"] += 1
    session["current_poll_id"] = None

    if session["current_index"] < len(session["problem_ids"]):
        await _send_next_quiz_poll(context, session)
    else:
        await _finish_quiz(context, session)


def register_handlers(application) -> None:
    """Register quiz callbacks and PollAnswerHandler."""
    application.add_handler(
        CallbackQueryHandler(quiz_menu_callback, pattern=r"^m:quiz$")
    )
    application.add_handler(
        CallbackQueryHandler(quiz_topic_selected_callback, pattern=r"^q:(mix|t:\d+)$")
    )
    application.add_handler(
        CallbackQueryHandler(
            quiz_length_selected_callback,
            pattern=r"^q:len:(mix|\d+):(5|10|20)$",
        )
    )
    application.add_handler(
        CallbackQueryHandler(quiz_cancel_callback, pattern=r"^q:cancel$")
    )
    application.add_handler(PollAnswerHandler(handle_quiz_poll_answer))

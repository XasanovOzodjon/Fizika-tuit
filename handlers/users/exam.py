"""Sessiya exam ticket simulator (/exam) combining theory & open problems with timing."""

import html
import logging
import time
from typing import Any

from telegram import Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from keyboards.inline import (
    exam_active_exists_keyboard,
    exam_finished_keyboard,
    exam_question_keyboard,
    exam_setup_keyboard,
    home_keyboard,
)
from states import (
    UserState,
    clear_exam_state,
    clear_practice_state,
    get_active_exam,
    get_user_state,
    set_active_exam,
    set_exam_waiting_input,
)
from utils import texts
from utils.answer_checker import check_numeric_answer, check_text_answer
from utils.db_api.queries import (
    ProblemDTO,
    get_choice_for_problem,
    get_problem_dto,
    pick_exam_ticket_problems,
    record_attempt,
)

logger = logging.getLogger(__name__)

_TICKET_CONFIGS: dict[int, tuple[int, int, int]] = {
    # requested_count -> (per_topic_choice, per_topic_open, time_limit_minutes)
    8: (1, 1, 15),
    12: (2, 1, 25),
}


def _format_duration(seconds: float) -> str:
    """Format elapsed/remaining seconds as MM:SS."""
    total_sec = max(0, int(round(seconds)))
    mins, secs = divmod(total_sec, 60)
    return f"{mins:02d}:{secs:02d}"


def _format_exam_question(
    problem: ProblemDTO,
    index: int,
    total: int,
    deadline_ts: float,
) -> str:
    """Format an exam ticket question with remaining time header."""
    remaining = deadline_ts - time.monotonic()
    timer_text = (
        f"⏱ {_format_duration(remaining)} qoldi"
        if remaining >= 0
        else f"⌛ Vaqt tugadi (+{_format_duration(-remaining)})"
    )
    kind_label = "Nazariy/test" if problem.answer_type == "choice" else "Hisoblash/masala"

    lines = [
        f"🎫 <b>Savol {index + 1}/{total}</b> | {html.escape(problem.topic_name)}",
        f"📌 <i>{kind_label}</i> | {timer_text}",
        "",
        html.escape(problem.text),
        "",
    ]
    if problem.answer_type == "choice":
        lines.append("🔘 <i>Variantlardan birini tanlang:</i>")
    elif problem.answer_type == "numeric":
        unit_hint = f" (birlik: <b>{html.escape(problem.unit)}</b>)" if problem.unit else ""
        lines.append(f"✍️ <i>Javobingizni son ko'rinishida yuboring{unit_hint}:</i>")
    else:
        lines.append("✍️ <i>Javobingizni matn ko'rinishida yuboring:</i>")
    return "\n".join(lines)


def _format_expected_answer(problem: ProblemDTO) -> str:
    """Format a concise expected answer string for the end-of-exam review."""
    if problem.answer_type == "choice":
        correct = next((c for c in problem.choices if c.is_correct), None)
        if correct:
            return f"{correct.label}) {correct.text}"
    if problem.unit:
        return f"{problem.correct_answer} {problem.unit}"
    return problem.correct_answer


async def _send_exam_question(
    chat_id: int,
    context: ContextTypes.DEFAULT_TYPE,
    session: dict[str, Any],
) -> None:
    """Send the current exam question and update waiting state."""
    idx: int = session["current_index"]
    problem_ids: list[int] = session["problem_ids"]
    total = len(problem_ids)

    while idx < total:
        problem = await get_problem_dto(problem_ids[idx])
        if problem is not None:
            break
        idx += 1
        session["current_index"] = idx
    else:
        await _finish_exam(chat_id, context, session)
        return

    expects_text = problem.answer_type in ("numeric", "text")
    set_exam_waiting_input(context.user_data, expects_text_input=expects_text)

    body = _format_exam_question(
        problem=problem,
        index=idx,
        total=total,
        deadline_ts=session["deadline_ts"],
    )
    markup = exam_question_keyboard(problem, index=idx)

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
            logger.warning("Failed to send exam image %s: %s", problem.image_url, exc)

    await context.bot.send_message(
        chat_id=chat_id,
        text=body,
        parse_mode=ParseMode.HTML,
        reply_markup=markup,
    )


async def _finish_exam(
    chat_id: int,
    context: ContextTypes.DEFAULT_TYPE,
    session: dict[str, Any],
) -> None:
    """Finalize the exam ticket, compute per-topic breakdown, and send mistake review."""
    clear_exam_state(context.user_data)

    results: list[dict[str, Any]] = session.get("results", [])
    total = len(session.get("problem_ids", []))
    answered = len(results)
    correct_count = sum(1 for r in results if r["is_correct"])
    percentage = (correct_count / total) * 100 if total > 0 else 0.0

    elapsed_sec = time.monotonic() - session["started_ts"]
    limit_sec = session["limit_minutes"] * 60
    time_status = (
        "✅ Vaqt ichida"
        if elapsed_sec <= limit_sec
        else f"⚠️ +{ _format_duration(elapsed_sec - limit_sec) } kechikish"
    )

    # Aggregate per-topic scores in topic order.
    topic_order: list[str] = []
    topic_totals: dict[str, list[int]] = {}
    for r in results:
        tname = r["topic_name"]
        if tname not in topic_totals:
            topic_order.append(tname)
            topic_totals[tname] = [0, 0]
        topic_totals[tname][1] += 1
        if r["is_correct"]:
            topic_totals[tname][0] += 1

    lines = [
        "🎓 <b>Sessiya bileti yakunlandi!</b>",
        "",
        f"• Natija: <b>{correct_count} / {total}</b> ({percentage:.1f}%)",
        f"• Baho: <b>{texts.exam_grade_label(percentage)}</b>",
        f"• Sarflangan vaqt: <b>{_format_duration(elapsed_sec)}</b> / "
        f"{_format_duration(limit_sec)} ({time_status})",
        f"• Javob berilgan: <b>{answered} / {total}</b>",
    ]

    if topic_order:
        lines.append("")
        lines.append("📚 <b>Bo'limlar kesimida:</b>")
        for tname in topic_order:
            ok, cnt = topic_totals[tname]
            lines.append(f"• {html.escape(tname)}: <b>{ok} / {cnt}</b>")

    mistakes = [r for r in results if not r["is_correct"]]
    if mistakes:
        lines.append("")
        lines.append("❌ <b>Xato qilingan yoki o'tkazib yuborilgan savollar:</b>")
        for item in mistakes[:6]:
            snippet = item["question"].replace("\n", " ").strip()
            if len(snippet) > 70:
                snippet = snippet[:67] + "..."
            lines.append(f"• <i>{html.escape(snippet)}</i>")
            lines.append(
                f"  Siz: <code>{html.escape(item['given'])}</code> | "
                f"To'g'ri: <code>{html.escape(item['expected'])}</code>"
            )
            if item.get("solution"):
                sol = item["solution"].replace("\n", " ").strip()
                if len(sol) > 150:
                    sol = sol[:147] + "..."
                lines.append(f"  💡 {html.escape(sol)}")
        if len(mistakes) > 6:
            lines.append(
                f"<i>...va yana {len(mistakes) - 6} ta savol (Xatolar bo'limida ko'rishingiz mumkin).</i>"
            )

    summary_text = "\n".join(lines)
    if len(summary_text) > 4000:
        summary_text = summary_text[:3990] + "\n..."

    await context.bot.send_message(
        chat_id=chat_id,
        text=summary_text,
        parse_mode=ParseMode.HTML,
        reply_markup=exam_finished_keyboard(has_mistakes=bool(mistakes)),
    )


async def _show_exam_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show ticket selection or active-exam prompt."""
    clear_practice_state(context.user_data)

    if get_active_exam(context.user_data) is not None:
        text = texts.EXAM_ACTIVE_EXISTS_TEXT
        markup = exam_active_exists_keyboard()
    else:
        text = texts.EXAM_INTRO_TEXT
        markup = exam_setup_keyboard()

    if update.callback_query is not None:
        query = update.callback_query
        await query.answer()
        try:
            await query.edit_message_text(
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=markup,
            )
            return
        except BadRequest:
            pass

    if update.effective_chat is not None:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=markup,
        )


async def exam_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /exam slash command."""
    await _show_exam_menu(update, context)


async def exam_menu_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle '🎫 Sessiya bileti (imtihon)' button (m:exam)."""
    await _show_exam_menu(update, context)


async def exam_start_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Create and start a new sessiya exam ticket (e:start:<8|12>)."""
    query = update.callback_query
    chat = update.effective_chat
    if query is None or not query.data or chat is None:
        return
    await query.answer()

    if get_active_exam(context.user_data) is not None:
        try:
            await query.edit_message_text(
                text=texts.EXAM_ACTIVE_EXISTS_TEXT,
                parse_mode=ParseMode.HTML,
                reply_markup=exam_active_exists_keyboard(),
            )
        except BadRequest:
            pass
        return

    try:
        ticket_size = int(query.data.split(":", 2)[2])
    except (IndexError, ValueError):
        return

    cfg = _TICKET_CONFIGS.get(ticket_size)
    if cfg is None:
        return

    per_choice, per_open, limit_minutes = cfg
    problems = await pick_exam_ticket_problems(
        per_topic_choice=per_choice,
        per_topic_open=per_open,
    )
    if not problems:
        try:
            await query.edit_message_text(
                text=texts.EXAM_EMPTY_TEXT,
                parse_mode=ParseMode.HTML,
                reply_markup=home_keyboard(),
            )
        except BadRequest:
            pass
        return

    now = time.monotonic()
    session: dict[str, Any] = {
        "problem_ids": [p.id for p in problems],
        "current_index": 0,
        "started_ts": now,
        "deadline_ts": now + limit_minutes * 60,
        "limit_minutes": limit_minutes,
        "results": [],
    }
    set_active_exam(
        context.user_data,
        session=session,
        expects_text_input=(problems[0].answer_type in ("numeric", "text")),
    )

    intro = (
        f"🎫 <b>Sessiya bileti boshlandi!</b>\n"
        f"• Savollar soni: <b>{len(problems)} ta</b>\n"
        f"• Ajratilgan vaqt: <b>{limit_minutes} daqiqa</b>\n\n"
        f"Omad tilaymiz!"
    )
    try:
        await query.edit_message_text(text=intro, parse_mode=ParseMode.HTML)
    except BadRequest:
        await context.bot.send_message(
            chat_id=chat.id,
            text=intro,
            parse_mode=ParseMode.HTML,
        )

    await _send_exam_question(chat.id, context, session)


async def exam_resume_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Re-send the current active exam ticket question (e:resume)."""
    query = update.callback_query
    chat = update.effective_chat
    if query is None or chat is None:
        return
    await query.answer()

    session = get_active_exam(context.user_data)
    if session is None:
        await _show_exam_menu(update, context)
        return

    await _send_exam_question(chat.id, context, session)


async def exam_finish_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Finish the active exam ticket early and display the report (e:finish)."""
    query = update.callback_query
    chat = update.effective_chat
    if query is None or chat is None:
        return
    await query.answer()

    session = get_active_exam(context.user_data)
    if session is None:
        await _show_exam_menu(update, context)
        return

    await _finish_exam(chat.id, context, session)


async def _record_exam_step_and_advance(
    chat_id: int,
    user_id: int,
    context: ContextTypes.DEFAULT_TYPE,
    session: dict[str, Any],
    problem: ProblemDTO,
    given_answer: str,
    is_correct: bool,
    save_attempt: bool = True,
) -> None:
    """Store exam result (and DB attempt if answered), then move to next question."""
    if save_attempt:
        await record_attempt(
            telegram_id=user_id,
            problem_id=problem.id,
            given_answer=given_answer,
            is_correct=is_correct,
        )

    session["results"].append(
        {
            "problem_id": problem.id,
            "topic_name": problem.topic_name,
            "question": problem.text,
            "given": given_answer,
            "expected": _format_expected_answer(problem),
            "is_correct": is_correct,
            "solution": problem.solution,
        }
    )
    session["current_index"] += 1

    if session["current_index"] < len(session["problem_ids"]):
        await _send_exam_question(chat_id, context, session)
    else:
        await _finish_exam(chat_id, context, session)


async def exam_choice_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle choice selection during an exam ticket (e:ans:<idx>:<choice_id>)."""
    query = update.callback_query
    user = update.effective_user
    chat = update.effective_chat
    if query is None or not query.data or user is None or chat is None:
        return

    parts = query.data.split(":")
    if len(parts) != 4:
        await query.answer()
        return
    try:
        idx = int(parts[2])
        choice_id = int(parts[3])
    except ValueError:
        await query.answer()
        return

    session = get_active_exam(context.user_data)
    if session is None or session.get("current_index") != idx:
        await query.answer(texts.STALE_BUTTON_TEXT, show_alert=True)
        return

    problem_id = session["problem_ids"][idx]
    problem = await get_problem_dto(problem_id)
    choice = await get_choice_for_problem(problem_id, choice_id)
    if problem is None or choice is None:
        await query.answer(texts.STALE_BUTTON_TEXT, show_alert=True)
        return

    await query.answer(f"Qabul qilindi: {choice.label}")
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except BadRequest:
        pass

    await _record_exam_step_and_advance(
        chat_id=chat.id,
        user_id=user.id,
        context=context,
        session=session,
        problem=problem,
        given_answer=choice.label,
        is_correct=choice.is_correct,
        save_attempt=True,
    )


async def exam_skip_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Skip the current exam question and mark it as unanswered/incorrect (e:skip:<idx>)."""
    query = update.callback_query
    user = update.effective_user
    chat = update.effective_chat
    if query is None or not query.data or user is None or chat is None:
        return

    try:
        idx = int(query.data.split(":", 2)[2])
    except (IndexError, ValueError):
        await query.answer()
        return

    session = get_active_exam(context.user_data)
    if session is None or session.get("current_index") != idx:
        await query.answer(texts.STALE_BUTTON_TEXT, show_alert=True)
        return

    problem = await get_problem_dto(session["problem_ids"][idx])
    if problem is None:
        await query.answer(texts.STALE_BUTTON_TEXT, show_alert=True)
        return

    await query.answer("O'tkazib yuborildi")
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except BadRequest:
        pass

    await _record_exam_step_and_advance(
        chat_id=chat.id,
        user_id=user.id,
        context=context,
        session=session,
        problem=problem,
        given_answer="O'tkazildi",
        is_correct=False,
        save_attempt=True,
    )


async def handle_exam_text_answer(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> bool:
    """Handle numeric/text input when UserState.WAITING_EXAM_ANSWER is active."""
    if get_user_state(context.user_data) != UserState.WAITING_EXAM_ANSWER:
        return False

    user = update.effective_user
    chat = update.effective_chat
    message = update.message
    session = get_active_exam(context.user_data)
    if user is None or chat is None or message is None or not message.text or session is None:
        clear_exam_state(context.user_data)
        return False

    idx: int = session["current_index"]
    if not (0 <= idx < len(session["problem_ids"])):
        clear_exam_state(context.user_data)
        return False

    problem = await get_problem_dto(session["problem_ids"][idx])
    if problem is None or problem.answer_type not in ("numeric", "text"):
        clear_exam_state(context.user_data)
        return False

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

    await message.reply_text("📝 Javob qabul qilindi.")
    await _record_exam_step_and_advance(
        chat_id=chat.id,
        user_id=user.id,
        context=context,
        session=session,
        problem=problem,
        given_answer=user_input,
        is_correct=is_correct,
        save_attempt=True,
    )
    return True


def register_handlers(application) -> None:
    """Register /exam command and sessiya ticket callbacks."""
    application.add_handler(CommandHandler("exam", exam_command))
    application.add_handler(CallbackQueryHandler(exam_menu_callback, pattern=r"^m:exam$"))
    application.add_handler(
        CallbackQueryHandler(exam_start_callback, pattern=r"^e:start:(8|12)$")
    )
    application.add_handler(
        CallbackQueryHandler(exam_resume_callback, pattern=r"^e:resume$")
    )
    application.add_handler(
        CallbackQueryHandler(exam_finish_callback, pattern=r"^e:finish$")
    )
    application.add_handler(
        CallbackQueryHandler(exam_choice_callback, pattern=r"^e:ans:\d+:\d+$")
    )
    application.add_handler(
        CallbackQueryHandler(exam_skip_callback, pattern=r"^e:skip:\d+$")
    )

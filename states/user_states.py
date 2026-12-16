"""Per-user state helpers stored in python-telegram-bot context dictionaries."""

from enum import StrEnum
from typing import Any


class UserState(StrEnum):
    """Possible conversational states for a user."""

    IDLE = "idle"
    WAITING_PRACTICE_ANSWER = "waiting_practice_answer"
    WAITING_EXAM_ANSWER = "waiting_exam_answer"


def get_user_state(user_data: dict[str, Any]) -> UserState:
    """Return the user's current state (defaulting to IDLE)."""
    raw = user_data.get("state", UserState.IDLE)
    try:
        return UserState(raw)
    except ValueError:
        return UserState.IDLE


def set_practice_problem(
    user_data: dict[str, Any],
    topic_id: int | None,
    problem_id: int,
    expects_text_input: bool,
    practice_mode: str = "topic",
) -> None:
    """Store the active practice problem and input expectation for a user."""
    user_data["practice_mode"] = practice_mode
    user_data["practice_topic_id"] = topic_id
    user_data["current_problem_id"] = problem_id
    user_data["current_problem_answered"] = False
    user_data["state"] = (
        UserState.WAITING_PRACTICE_ANSWER if expects_text_input else UserState.IDLE
    )


def mark_practice_answered(user_data: dict[str, Any]) -> None:
    """Mark the current practice problem as answered and return state to IDLE."""
    user_data["current_problem_answered"] = True
    user_data["state"] = UserState.IDLE


def clear_practice_state(user_data: dict[str, Any]) -> None:
    """Reset active practice tracking when leaving practice mode."""
    user_data.pop("practice_mode", None)
    user_data.pop("practice_topic_id", None)
    user_data.pop("current_problem_id", None)
    user_data.pop("current_problem_answered", None)
    if get_user_state(user_data) == UserState.WAITING_PRACTICE_ANSWER:
        user_data["state"] = UserState.IDLE


def get_active_exam(user_data: dict[str, Any]) -> dict[str, Any] | None:
    """Return the active exam ticket session dict for a user, if any."""
    return user_data.get("active_exam")


def set_active_exam(
    user_data: dict[str, Any],
    session: dict[str, Any],
    expects_text_input: bool,
) -> None:
    """Store active exam ticket state and input expectation."""
    user_data["active_exam"] = session
    user_data["state"] = (
        UserState.WAITING_EXAM_ANSWER if expects_text_input else UserState.IDLE
    )


def set_exam_waiting_input(user_data: dict[str, Any], expects_text_input: bool) -> None:
    """Update conversational state for the current exam ticket question."""
    user_data["state"] = (
        UserState.WAITING_EXAM_ANSWER if expects_text_input else UserState.IDLE
    )


def clear_exam_state(user_data: dict[str, Any]) -> dict[str, Any] | None:
    """Remove any active exam ticket session and reset exam waiting state."""
    session = user_data.pop("active_exam", None)
    if get_user_state(user_data) == UserState.WAITING_EXAM_ANSWER:
        user_data["state"] = UserState.IDLE
    return session


def get_active_quiz(bot_data: dict[str, Any], user_id: int) -> dict[str, Any] | None:
    """Return the active quiz session dict for a user, if any."""
    quizzes = bot_data.setdefault("active_quizzes", {})
    return quizzes.get(user_id)


def set_active_quiz(
    bot_data: dict[str, Any],
    user_id: int,
    session: dict[str, Any],
) -> None:
    """Register an active quiz session for a user."""
    quizzes = bot_data.setdefault("active_quizzes", {})
    quizzes[user_id] = session


def remove_active_quiz(bot_data: dict[str, Any], user_id: int) -> dict[str, Any] | None:
    """Remove and return a user's active quiz session, cleaning poll mappings."""
    quizzes = bot_data.setdefault("active_quizzes", {})
    session = quizzes.pop(user_id, None)
    if session:
        polls = bot_data.setdefault("quiz_polls", {})
        poll_id = session.get("current_poll_id")
        if poll_id:
            polls.pop(poll_id, None)
    return session

"""Inline keyboards for navigation, practice problems, and quiz setup."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from utils import texts
from utils.db_api.queries import ProblemDTO, TopicDTO


def home_button() -> InlineKeyboardButton:
    """Return the standard 'Bosh menyu' inline button."""
    return InlineKeyboardButton(texts.BTN_HOME, callback_data="m:home")


def home_keyboard() -> InlineKeyboardMarkup:
    """Return a single-button keyboard pointing back to the main menu."""
    return InlineKeyboardMarkup([[home_button()]])


def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Build the main menu inline keyboard."""
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(texts.BTN_PRACTICE, callback_data="m:practice")],
            [InlineKeyboardButton(texts.BTN_QUIZ, callback_data="m:quiz")],
            [InlineKeyboardButton(texts.BTN_EXAM, callback_data="m:exam")],
            [
                InlineKeyboardButton(texts.BTN_MISTAKES, callback_data="m:mistakes"),
                InlineKeyboardButton(texts.BTN_FORMULAS, callback_data="m:formulas"),
            ],
            [
                InlineKeyboardButton(texts.BTN_STATS, callback_data="m:stats"),
                InlineKeyboardButton(texts.BTN_HELP, callback_data="m:help"),
            ],
        ]
    )


def practice_topics_keyboard(topics: list[TopicDTO]) -> InlineKeyboardMarkup:
    """Build topic selection keyboard for practice mode."""
    rows: list[list[InlineKeyboardButton]] = []
    for topic in topics:
        label = f"📘 {topic.name} ({topic.problem_count})"
        rows.append([InlineKeyboardButton(label, callback_data=f"t:{topic.id}")])
    rows.append([home_button()])
    return InlineKeyboardMarkup(rows)


def practice_problem_keyboard(
    problem: ProblemDTO,
    topic_id: int,
    show_solution_btn: bool = True,
    next_callback: str | None = None,
) -> InlineKeyboardMarkup:
    """Build inline keyboard for an active practice or mistake-review problem."""
    rows: list[list[InlineKeyboardButton]] = []

    if problem.answer_type == "choice" and problem.choices:
        for choice in problem.choices:
            btn_text = f"{choice.label}) {choice.text}"
            # Keep button label tidy while leaving callback_data compact (< 64 bytes).
            if len(btn_text) > 60:
                btn_text = btn_text[:57] + "..."
            rows.append(
                [
                    InlineKeyboardButton(
                        btn_text,
                        callback_data=f"a:{problem.id}:{choice.id}",
                    )
                ]
            )

    nav_row: list[InlineKeyboardButton] = [
        InlineKeyboardButton(
            texts.BTN_NEXT,
            callback_data=next_callback or f"p:next:{topic_id}",
        )
    ]
    if show_solution_btn:
        nav_row.append(
            InlineKeyboardButton(texts.BTN_SOLUTION, callback_data=f"p:sol:{problem.id}")
        )
    rows.append(nav_row)
    rows.append([home_button()])
    return InlineKeyboardMarkup(rows)


def practice_after_answer_keyboard(
    topic_id: int,
    next_callback: str | None = None,
) -> InlineKeyboardMarkup:
    """Build post-answer navigation keyboard for practice or mistake-review mode."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    texts.BTN_NEXT,
                    callback_data=next_callback or f"p:next:{topic_id}",
                )
            ],
            [home_button()],
        ]
    )


def quiz_topics_keyboard(topics: list[TopicDTO]) -> InlineKeyboardMarkup:
    """Build topic selection keyboard for quiz mode, including 'Aralash'."""
    rows: list[list[InlineKeyboardButton]] = [
        [InlineKeyboardButton(texts.BTN_MIXED, callback_data="q:mix")]
    ]
    for topic in topics:
        label = f"📝 {topic.name} ({topic.problem_count})"
        rows.append([InlineKeyboardButton(label, callback_data=f"q:t:{topic.id}")])
    rows.append([home_button()])
    return InlineKeyboardMarkup(rows)


def quiz_length_keyboard(topic_key: str) -> InlineKeyboardMarkup:
    """Build question-count selection keyboard (5, 10, or 20) for quiz mode."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("5 ta savol", callback_data=f"q:len:{topic_key}:5"),
                InlineKeyboardButton("10 ta savol", callback_data=f"q:len:{topic_key}:10"),
                InlineKeyboardButton("20 ta savol", callback_data=f"q:len:{topic_key}:20"),
            ],
            [home_button()],
        ]
    )


def quiz_active_keyboard() -> InlineKeyboardMarkup:
    """Build keyboard shown when user already has an active quiz."""
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(texts.BTN_CANCEL_QUIZ, callback_data="q:cancel")],
            [home_button()],
        ]
    )


def quiz_finished_keyboard() -> InlineKeyboardMarkup:
    """Build keyboard shown at the end of a completed quiz."""
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(texts.BTN_NEW_QUIZ, callback_data="m:quiz")],
            [home_button()],
        ]
    )


def formula_topics_keyboard(topics: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    """Build topic list keyboard for the formula reference section."""
    rows: list[list[InlineKeyboardButton]] = [
        [InlineKeyboardButton(title, callback_data=f"f:t:{slug}:0")]
        for slug, title in topics
    ]
    rows.append([home_button()])
    return InlineKeyboardMarkup(rows)


def formula_detail_keyboard(
    slug: str,
    page_idx: int,
    page_titles: list[str],
    practice_topic_id: int | None = None,
) -> InlineKeyboardMarkup:
    """Build navigation keyboard for formula subtopic pages."""
    rows: list[list[InlineKeyboardButton]] = []
    for idx, sub_title in enumerate(page_titles):
        prefix = "✅ " if idx == page_idx else "📄 "
        rows.append(
            [InlineKeyboardButton(f"{prefix}{sub_title}", callback_data=f"f:t:{slug}:{idx}")]
        )
    if practice_topic_id is not None:
        rows.append(
            [
                InlineKeyboardButton(
                    "📚 Shu mavzuda mashq qilish",
                    callback_data=f"t:{practice_topic_id}",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton("⬅️ Bo'limlar", callback_data="m:formulas"),
            home_button(),
        ]
    )
    return InlineKeyboardMarkup(rows)


def exam_setup_keyboard() -> InlineKeyboardMarkup:
    """Build ticket type selection keyboard for the sessiya exam simulator."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🎫 Standart bilet (8 savol · 15 daq)",
                    callback_data="e:start:8",
                )
            ],
            [
                InlineKeyboardButton(
                    "🎓 Kengaytirilgan bilet (12 savol · 25 daq)",
                    callback_data="e:start:12",
                )
            ],
            [home_button()],
        ]
    )


def exam_active_exists_keyboard() -> InlineKeyboardMarkup:
    """Build keyboard when the user already has an in-progress exam ticket."""
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(texts.BTN_CONTINUE_EXAM, callback_data="e:resume")],
            [InlineKeyboardButton(texts.BTN_FINISH_EXAM, callback_data="e:finish")],
            [home_button()],
        ]
    )


def exam_question_keyboard(problem: ProblemDTO, index: int) -> InlineKeyboardMarkup:
    """Build inline keyboard for a single question inside an exam ticket."""
    rows: list[list[InlineKeyboardButton]] = []
    if problem.answer_type == "choice" and problem.choices:
        for choice in problem.choices:
            btn_text = f"{choice.label}) {choice.text}"
            if len(btn_text) > 60:
                btn_text = btn_text[:57] + "..."
            rows.append(
                [
                    InlineKeyboardButton(
                        btn_text,
                        callback_data=f"e:ans:{index}:{choice.id}",
                    )
                ]
            )
    rows.append(
        [
            InlineKeyboardButton(texts.BTN_SKIP_EXAM, callback_data=f"e:skip:{index}"),
            InlineKeyboardButton(texts.BTN_FINISH_EXAM, callback_data="e:finish"),
        ]
    )
    return InlineKeyboardMarkup(rows)


def exam_finished_keyboard(has_mistakes: bool = False) -> InlineKeyboardMarkup:
    """Build keyboard shown after finishing an exam ticket."""
    rows: list[list[InlineKeyboardButton]] = []
    if has_mistakes:
        rows.append(
            [InlineKeyboardButton(texts.BTN_MISTAKES, callback_data="m:mistakes")]
        )
    rows.append([InlineKeyboardButton(texts.BTN_NEW_EXAM, callback_data="m:exam")])
    rows.append([home_button()])
    return InlineKeyboardMarkup(rows)

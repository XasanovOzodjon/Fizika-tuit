"""Async-safe Django ORM queries wrapped with sync_to_async."""

from dataclasses import dataclass
from datetime import datetime, timedelta
import random

from asgiref.sync import sync_to_async
from django.db.models import Count, Q
from django.utils import timezone

from quiz.models import Attempt, BotUser, Choice, Problem, Topic


@dataclass(frozen=True, slots=True)
class TopicDTO:
    id: int
    name: str
    slug: str
    order: int
    problem_count: int = 0


@dataclass(frozen=True, slots=True)
class ChoiceDTO:
    id: int
    label: str
    text: str
    is_correct: bool


@dataclass(frozen=True, slots=True)
class ProblemDTO:
    id: int
    topic_id: int
    topic_name: str
    text: str
    image_url: str | None
    answer_type: str
    correct_answer: str
    numeric_tolerance: float
    unit: str
    solution: str
    difficulty: int
    choices: list[ChoiceDTO]


@dataclass(frozen=True, slots=True)
class TopicStatDTO:
    topic_name: str
    total: int
    correct: int


@dataclass(frozen=True, slots=True)
class RecentAttemptDTO:
    problem_text: str
    topic_name: str
    given_answer: str
    is_correct: bool
    created_at: datetime


@dataclass(frozen=True, slots=True)
class UserStatsDTO:
    total_attempts: int
    correct_count: int
    topic_stats: list[TopicStatDTO]
    recent_attempts: list[RecentAttemptDTO]


@dataclass(frozen=True, slots=True)
class AdminStatsDTO:
    total_users: int
    total_attempts: int
    active_users_7d: int


def _problem_to_dto(problem: Problem) -> ProblemDTO:
    """Materialize a Problem ORM model and its choices into an immutable DTO."""
    choices = [
        ChoiceDTO(
            id=c.id,
            label=c.label,
            text=c.text,
            is_correct=c.is_correct,
        )
        for c in problem.choices.all()
    ]
    return ProblemDTO(
        id=problem.id,
        topic_id=problem.topic_id,
        topic_name=problem.topic.name,
        text=problem.text,
        image_url=problem.image_url,
        answer_type=problem.answer_type,
        correct_answer=problem.correct_answer,
        numeric_tolerance=problem.numeric_tolerance,
        unit=problem.unit,
        solution=problem.solution,
        difficulty=problem.difficulty,
        choices=choices,
    )


@sync_to_async
def get_or_create_bot_user(
    telegram_id: int,
    first_name: str = "",
    username: str = "",
    is_admin: bool = False,
) -> BotUser:
    """Register or refresh a Telegram user record."""
    user, created = BotUser.objects.get_or_create(
        telegram_id=telegram_id,
        defaults={
            "first_name": first_name or "",
            "username": username or "",
            "is_admin": is_admin,
        },
    )
    if not created:
        fields_to_update: list[str] = []
        clean_first = first_name or ""
        clean_username = username or ""
        if user.first_name != clean_first:
            user.first_name = clean_first
            fields_to_update.append("first_name")
        if user.username != clean_username:
            user.username = clean_username
            fields_to_update.append("username")
        if user.is_admin != is_admin:
            user.is_admin = is_admin
            fields_to_update.append("is_admin")
        if fields_to_update:
            user.save(update_fields=fields_to_update)
    return user


@sync_to_async
def get_active_topics_with_counts() -> list[TopicDTO]:
    """Return topics that have at least one active problem."""
    topics = (
        Topic.objects.annotate(
            active_count=Count("problems", filter=Q(problems__is_active=True))
        )
        .filter(active_count__gt=0)
        .order_by("order", "id")
    )
    return [
        TopicDTO(
            id=t.id,
            name=t.name,
            slug=t.slug,
            order=t.order,
            problem_count=t.active_count,
        )
        for t in topics
    ]


@sync_to_async
def get_active_topics_for_quiz() -> list[TopicDTO]:
    """Return topics that have at least one active choice problem."""
    topics = (
        Topic.objects.annotate(
            choice_count=Count(
                "problems",
                filter=Q(
                    problems__is_active=True,
                    problems__answer_type=Problem.AnswerType.CHOICE,
                ),
            )
        )
        .filter(choice_count__gt=0)
        .order_by("order", "id")
    )
    return [
        TopicDTO(
            id=t.id,
            name=t.name,
            slug=t.slug,
            order=t.order,
            problem_count=t.choice_count,
        )
        for t in topics
    ]


@sync_to_async
def get_topic_by_id(topic_id: int) -> TopicDTO | None:
    """Fetch a single topic by primary key."""
    topic = Topic.objects.filter(id=topic_id).first()
    if not topic:
        return None
    return TopicDTO(
        id=topic.id,
        name=topic.name,
        slug=topic.slug,
        order=topic.order,
    )


@sync_to_async
def get_topic_by_slug(slug: str) -> TopicDTO | None:
    """Fetch a single topic by slug."""
    topic = Topic.objects.filter(slug=slug).first()
    if not topic:
        return None
    return TopicDTO(
        id=topic.id,
        name=topic.name,
        slug=topic.slug,
        order=topic.order,
    )


def _get_unresolved_mistake_ids_sync(telegram_id: int) -> list[int]:
    """Return active problem IDs whose latest attempt by the user is incorrect."""
    attempts = (
        Attempt.objects.filter(
            user__telegram_id=telegram_id,
            problem__is_active=True,
        )
        .order_by("-created_at", "-id")
        .values_list("problem_id", "is_correct")
    )
    seen_problems: set[int] = set()
    mistake_ids: list[int] = []
    for problem_id, is_correct in attempts:
        if problem_id in seen_problems:
            continue
        seen_problems.add(problem_id)
        if not is_correct:
            mistake_ids.append(problem_id)
    return mistake_ids


@sync_to_async
def get_unresolved_mistake_count(telegram_id: int) -> int:
    """Count how many active problems currently have an incorrect latest attempt."""
    return len(_get_unresolved_mistake_ids_sync(telegram_id))


@sync_to_async
def pick_mistake_problem(
    telegram_id: int,
    exclude_problem_id: int | None = None,
) -> tuple[ProblemDTO | None, int]:
    """Pick an unresolved mistake problem and return (problem, total_mistakes)."""
    pool = _get_unresolved_mistake_ids_sync(telegram_id)
    total = len(pool)
    if not pool:
        return None, 0

    candidates = (
        [pid for pid in pool if pid != exclude_problem_id]
        if exclude_problem_id in pool and len(pool) > 1
        else pool
    )
    chosen_id = random.choice(candidates)
    problem = (
        Problem.objects.select_related("topic")
        .prefetch_related("choices")
        .get(id=chosen_id)
    )
    return _problem_to_dto(problem), total


@sync_to_async
def pick_exam_ticket_problems(
    per_topic_choice: int = 1,
    per_topic_open: int = 1,
) -> list[ProblemDTO]:
    """Build a balanced exam ticket drawing choice + open problems from each active topic."""
    topics = list(Topic.objects.order_by("order", "id"))
    ticket: list[ProblemDTO] = []

    for topic in topics:
        choice_qs = list(
            Problem.objects.filter(
                topic=topic,
                is_active=True,
                answer_type=Problem.AnswerType.CHOICE,
            )
            .select_related("topic")
            .prefetch_related("choices")
        )
        valid_choices = [
            p
            for p in choice_qs
            if 2 <= p.choices.count() <= 10
            and sum(1 for c in p.choices.all() if c.is_correct) == 1
        ]
        open_qs = list(
            Problem.objects.filter(
                topic=topic,
                is_active=True,
                answer_type__in=[Problem.AnswerType.NUMERIC, Problem.AnswerType.TEXT],
            )
            .select_related("topic")
            .prefetch_related("choices")
        )
        random.shuffle(valid_choices)
        random.shuffle(open_qs)

        selected = valid_choices[:per_topic_choice] + open_qs[:per_topic_open]
        # Top up if one category was short so ticket stays full when problems exist.
        needed = (per_topic_choice + per_topic_open) - len(selected)
        if needed > 0:
            selected_ids = {p.id for p in selected}
            leftovers = [p for p in valid_choices + open_qs if p.id not in selected_ids]
            random.shuffle(leftovers)
            selected.extend(leftovers[:needed])

        ticket.extend(_problem_to_dto(p) for p in selected)

    return ticket


@sync_to_async
def pick_practice_problem(
    topic_id: int,
    telegram_id: int,
    exclude_problem_id: int | None = None,
) -> ProblemDTO | None:
    """Pick an active practice problem in a topic, prioritizing unsolved ones."""
    qs = Problem.objects.filter(topic_id=topic_id, is_active=True).select_related("topic").prefetch_related("choices")
    all_ids = list(qs.values_list("id", flat=True))
    if not all_ids:
        return None

    attempted_ids = set(
        Attempt.objects.filter(
            user__telegram_id=telegram_id,
            problem_id__in=all_ids,
        ).values_list("problem_id", flat=True)
    )
    unattempted_ids = [pid for pid in all_ids if pid not in attempted_ids]
    pool = unattempted_ids if unattempted_ids else all_ids

    if exclude_problem_id in pool and len(pool) > 1:
        pool = [pid for pid in pool if pid != exclude_problem_id]

    chosen_id = random.choice(pool)
    problem = (
        Problem.objects.select_related("topic")
        .prefetch_related("choices")
        .get(id=chosen_id)
    )
    return _problem_to_dto(problem)


@sync_to_async
def get_problem_dto(problem_id: int) -> ProblemDTO | None:
    """Fetch a problem DTO by ID."""
    problem = (
        Problem.objects.select_related("topic")
        .prefetch_related("choices")
        .filter(id=problem_id, is_active=True)
        .first()
    )
    if not problem:
        return None
    return _problem_to_dto(problem)


@sync_to_async
def get_choice_for_problem(problem_id: int, choice_id: int) -> ChoiceDTO | None:
    """Fetch a specific Choice belonging to a Problem."""
    choice = Choice.objects.filter(id=choice_id, problem_id=problem_id).first()
    if not choice:
        return None
    return ChoiceDTO(
        id=choice.id,
        label=choice.label,
        text=choice.text,
        is_correct=choice.is_correct,
    )


@sync_to_async
def record_attempt(
    telegram_id: int,
    problem_id: int,
    given_answer: str,
    is_correct: bool,
) -> None:
    """Save an Attempt row for the given Telegram user."""
    user, _ = BotUser.objects.get_or_create(telegram_id=telegram_id)
    Attempt.objects.create(
        user=user,
        problem_id=problem_id,
        given_answer=str(given_answer)[:255],
        is_correct=is_correct,
    )


@sync_to_async
def pick_quiz_problem_ids(topic_id: int | None, count: int) -> list[int]:
    """Select up to `count` randomized active choice problem IDs for a quiz."""
    qs = Problem.objects.filter(
        is_active=True,
        answer_type=Problem.AnswerType.CHOICE,
    ).prefetch_related("choices")
    if topic_id is not None:
        qs = qs.filter(topic_id=topic_id)

    valid_ids: list[int] = []
    for problem in qs:
        choices = list(problem.choices.all())
        correct_count = sum(1 for c in choices if c.is_correct)
        if 2 <= len(choices) <= 10 and correct_count == 1:
            valid_ids.append(problem.id)

    random.shuffle(valid_ids)
    return valid_ids[:count]


@sync_to_async
def get_user_stats_data(telegram_id: int) -> UserStatsDTO:
    """Aggregate total, per-topic, and recent 5 attempt statistics for a user."""
    user = BotUser.objects.filter(telegram_id=telegram_id).first()
    if not user:
        return UserStatsDTO(
            total_attempts=0,
            correct_count=0,
            topic_stats=[],
            recent_attempts=[],
        )

    attempts_qs = Attempt.objects.filter(user=user).select_related("problem__topic")
    total_attempts = attempts_qs.count()
    correct_count = attempts_qs.filter(is_correct=True).count()

    topic_rows = (
        attempts_qs.values("problem__topic__name", "problem__topic__order")
        .annotate(
            total=Count("id"),
            correct=Count("id", filter=Q(is_correct=True)),
        )
        .order_by("problem__topic__order", "problem__topic__name")
    )
    topic_stats = [
        TopicStatDTO(
            topic_name=row["problem__topic__name"],
            total=row["total"],
            correct=row["correct"],
        )
        for row in topic_rows
    ]

    recent_qs = attempts_qs.order_by("-created_at")[:5]
    recent_attempts = [
        RecentAttemptDTO(
            problem_text=a.problem.text,
            topic_name=a.problem.topic.name,
            given_answer=a.given_answer,
            is_correct=a.is_correct,
            created_at=a.created_at,
        )
        for a in recent_qs
    ]

    return UserStatsDTO(
        total_attempts=total_attempts,
        correct_count=correct_count,
        topic_stats=topic_stats,
        recent_attempts=recent_attempts,
    )


@sync_to_async
def get_admin_stats_data() -> AdminStatsDTO:
    """Compute overall user and attempt metrics for administrators."""
    seven_days_ago = timezone.now() - timedelta(days=7)
    total_users = BotUser.objects.count()
    total_attempts = Attempt.objects.count()
    active_users_7d = (
        Attempt.objects.filter(created_at__gte=seven_days_ago)
        .values("user_id")
        .distinct()
        .count()
    )
    return AdminStatsDTO(
        total_users=total_users,
        total_attempts=total_attempts,
        active_users_7d=active_users_7d,
    )


@sync_to_async
def get_all_user_telegram_ids() -> list[int]:
    """Return all registered Telegram user IDs for admin broadcasts."""
    return list(BotUser.objects.values_list("telegram_id", flat=True))

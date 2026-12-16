"""Management command to import physics problems idempotently from JSON."""

import json
from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from quiz.models import Choice, Problem, Topic


class Command(BaseCommand):
    """Import or update physics topics, problems, and choices from a JSON file."""

    help = "Import physics problems from a JSON file idempotently."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "json_path",
            nargs="?",
            default="data/problems.json",
            help="Path to the problems JSON file (default: data/problems.json).",
        )

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        json_path = Path(options["json_path"])
        if not json_path.exists():
            raise CommandError(f"JSON file not found: {json_path}")

        try:
            payload = json.loads(json_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise CommandError(f"Invalid JSON in {json_path}: {exc}") from exc

        topics_data = payload.get("topics")
        if not isinstance(topics_data, list):
            raise CommandError("JSON must contain a top-level 'topics' list.")

        topics_created = 0
        topics_updated = 0
        problems_created = 0
        problems_updated = 0
        choices_created = 0
        choices_updated = 0

        for idx, topic_item in enumerate(topics_data, start=1):
            slug = str(topic_item.get("slug", "")).strip()
            name = str(topic_item.get("name", "")).strip()
            if not slug or not name:
                raise CommandError(f"Topic at index {idx} must have non-empty 'name' and 'slug'.")

            order = int(topic_item.get("order", idx))
            topic, t_created = Topic.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "order": order},
            )
            if t_created:
                topics_created += 1
            else:
                topics_updated += 1

            problems_list = topic_item.get("problems", [])
            if not isinstance(problems_list, list):
                raise CommandError(f"'problems' for topic '{slug}' must be a list.")

            for p_idx, prob_item in enumerate(problems_list, start=1):
                text = str(prob_item.get("text", "")).strip()
                answer_type = str(prob_item.get("answer_type", "")).strip()
                correct_answer = str(prob_item.get("correct_answer", "")).strip()

                if not text:
                    raise CommandError(f"Problem #{p_idx} in topic '{slug}' has empty 'text'.")
                if answer_type not in (
                    Problem.AnswerType.NUMERIC,
                    Problem.AnswerType.TEXT,
                    Problem.AnswerType.CHOICE,
                ):
                    raise CommandError(
                        f"Invalid answer_type '{answer_type}' in topic '{slug}', problem #{p_idx}."
                    )

                choices_data = prob_item.get("choices", []) or []
                if answer_type == Problem.AnswerType.CHOICE:
                    if len(choices_data) < 2:
                        raise CommandError(
                            f"Choice problem #{p_idx} in topic '{slug}' must have at least 2 choices."
                        )
                    correct_choices = [c for c in choices_data if bool(c.get("is_correct"))]
                    if len(correct_choices) != 1:
                        raise CommandError(
                            f"Choice problem #{p_idx} in topic '{slug}' must have exactly one is_correct=true."
                        )
                    if not correct_answer:
                        correct_answer = str(correct_choices[0].get("label", "")).strip()

                if not correct_answer:
                    raise CommandError(
                        f"Problem #{p_idx} in topic '{slug}' must specify 'correct_answer'."
                    )

                problem, p_created = Problem.objects.update_or_create(
                    topic=topic,
                    text=text,
                    defaults={
                        "image_url": prob_item.get("image_url") or None,
                        "answer_type": answer_type,
                        "correct_answer": correct_answer,
                        "numeric_tolerance": float(prob_item.get("numeric_tolerance", 0.01)),
                        "unit": str(prob_item.get("unit", "") or "").strip(),
                        "solution": str(prob_item.get("solution", "") or "").strip(),
                        "difficulty": int(prob_item.get("difficulty", 1)),
                        "is_active": bool(prob_item.get("is_active", True)),
                    },
                )
                if p_created:
                    problems_created += 1
                else:
                    problems_updated += 1

                # Synchronize choices idempotently by label while removing stale labels.
                seen_labels: list[str] = []
                if answer_type == Problem.AnswerType.CHOICE:
                    for c_item in choices_data:
                        label = str(c_item.get("label", "")).strip()
                        c_text = str(c_item.get("text", "")).strip()
                        is_correct = bool(c_item.get("is_correct", False))
                        if not label or not c_text:
                            raise CommandError(
                                f"Choice in problem #{p_idx} (topic '{slug}') needs 'label' and 'text'."
                            )
                        seen_labels.append(label)
                        _, c_created = Choice.objects.update_or_create(
                            problem=problem,
                            label=label,
                            defaults={"text": c_text, "is_correct": is_correct},
                        )
                        if c_created:
                            choices_created += 1
                        else:
                            choices_updated += 1
                    problem.choices.exclude(label__in=seen_labels).delete()
                else:
                    problem.choices.all().delete()

        summary = (
            f"Import complete: "
            f"topics(created={topics_created}, updated={topics_updated}), "
            f"problems(created={problems_created}, updated={problems_updated}), "
            f"choices(created={choices_created}, updated={choices_updated})."
        )
        self.stdout.write(self.style.SUCCESS(summary))

"""Django ORM models for the physics quiz and practice bot."""

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Topic(models.Model):
    """Physics topic grouping practice and quiz problems."""

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self) -> str:
        return self.name


class Problem(models.Model):
    """A single physics problem supporting numeric, text, or choice answers."""

    class AnswerType(models.TextChoices):
        NUMERIC = "numeric", "Numeric"
        TEXT = "text", "Text"
        CHOICE = "choice", "Choice"

    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name="problems",
    )
    text = models.TextField()
    image_url = models.URLField(max_length=500, blank=True, null=True)
    answer_type = models.CharField(
        max_length=16,
        choices=AnswerType.choices,
        default=AnswerType.CHOICE,
    )
    correct_answer = models.CharField(max_length=255)
    numeric_tolerance = models.FloatField(default=0.01)
    unit = models.CharField(max_length=64, blank=True, default="")
    solution = models.TextField(blank=True, default="")
    difficulty = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(3)],
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["topic__order", "id"]

    def __str__(self) -> str:
        preview = self.text[:50].replace("\n", " ")
        return f"[{self.topic.slug}] {preview}"


class Choice(models.Model):
    """Answer option for a multiple-choice physics problem."""

    problem = models.ForeignKey(
        Problem,
        on_delete=models.CASCADE,
        related_name="choices",
    )
    label = models.CharField(max_length=16)
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]

    def clean(self) -> None:
        if self.is_correct and self.problem_id:
            others = Choice.objects.filter(
                problem_id=self.problem_id,
                is_correct=True,
            ).exclude(pk=self.pk)
            if others.exists():
                raise ValidationError("A choice problem can only have one correct choice.")

    def __str__(self) -> str:
        mark = "*" if self.is_correct else ""
        return f"{self.label}{mark}: {self.text}"


class BotUser(models.Model):
    """Registered Telegram bot user."""

    telegram_id = models.BigIntegerField(unique=True)
    first_name = models.CharField(max_length=255, blank=True, default="")
    username = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    is_admin = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        handle = f"@{self.username}" if self.username else str(self.telegram_id)
        return f"{self.first_name} ({handle})".strip()


class Attempt(models.Model):
    """Recorded user answer attempt on a physics problem."""

    user = models.ForeignKey(
        BotUser,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    problem = models.ForeignKey(
        Problem,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    given_answer = models.CharField(max_length=255)
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        status = "OK" if self.is_correct else "WRONG"
        return f"{self.user.telegram_id} -> #{self.problem_id} ({status})"

from telegram.ext import Application

from .errors import error_handler
from .users import admin, exam, fallback, formulas, help, practice, quiz, start, stats


def register_handlers(application: Application) -> None:
    """Register all user, quiz, practice, exam, formulas, admin, fallback, and error handlers."""
    start.register_handlers(application)
    help.register_handlers(application)
    stats.register_handlers(application)
    formulas.register_handlers(application)
    exam.register_handlers(application)
    admin.register_handlers(application)
    quiz.register_handlers(application)
    practice.register_handlers(application)
    fallback.register_handlers(application)

    application.add_error_handler(error_handler)

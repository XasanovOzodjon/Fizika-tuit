from telegram import Update
from telegram.ext import Application, TypeHandler

from .user_middleware import register_user_middleware


def register_middlewares(application: Application) -> None:
    """Register pre-processing handlers in group -1 across all updates."""
    application.add_handler(
        TypeHandler(Update, register_user_middleware),
        group=-1,
    )

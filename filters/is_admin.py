"""Custom python-telegram-bot filter for checking ADMIN_IDS."""

from telegram import Update
from telegram.ext.filters import UpdateFilter

from data.config import ADMIN_IDS


class IsAdminFilter(UpdateFilter):
    """Allow updates only from users whose Telegram ID is listed in ADMIN_IDS."""

    def filter(self, update: Update) -> bool:
        user = update.effective_user
        return bool(user and user.id in ADMIN_IDS)


is_admin_filter = IsAdminFilter()

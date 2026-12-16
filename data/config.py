"""Runtime configuration loaded from environment variables (and optional .env file)."""

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def _load_env_file() -> None:
    """Populate os.environ from project-root .env using stdlib only."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.is_file():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def _parse_admin_ids(raw: str) -> list[int]:
    """Parse comma-separated Telegram admin IDs from environment text."""
    admin_ids: list[int] = []
    for part in raw.split(","):
        token = part.strip()
        if not token:
            continue
        try:
            admin_ids.append(int(token))
        except ValueError:
            logger.warning("Ignoring invalid admin ID in ADMIN_IDS: %r", token)
    return admin_ids


_load_env_file()

BOT_TOKEN: str = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_IDS: list[int] = _parse_admin_ids(os.environ.get("ADMIN_IDS", ""))

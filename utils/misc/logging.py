"""Console logging configuration for the bot."""

import logging
import sys


def setup_logging() -> None:
    """Configure root console logging at INFO level."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s",
        stream=sys.stdout,
        force=True,
    )
    # Reduce noisy HTTP client logs from httpx used by python-telegram-bot v20+.
    logging.getLogger("httpx").setLevel(logging.WARNING)

"""Entry point of the application."""

import logging
import sys

from app.config import settings
from app.logging_config import setup_logging

logger = logging.getLogger(__name__)


class ConfigError(Exception):
    """Raised when a required setting is missing."""


def require_api_key() -> str:
    """Return the API key, or fail early with a clear message."""
    if not settings.llm_api_key:
        raise ConfigError("LLM_API_KEY is not set. Add it to your .env file.")
    return settings.llm_api_key


def main() -> None:
    setup_logging(settings.log_level)
    logger.info("Starting application in %s mode", settings.app_env)

    try:
        require_api_key()
    except ConfigError as error:
        logger.error("Configuration problem: %s", error)
        sys.exit(1)

    logger.info("Configuration OK")


if __name__ == "__main__":
    main()
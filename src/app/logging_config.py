"""Logging setup for the application."""

import logging


def setup_logging(level: str = "INFO") -> None:
    """Configure logging once, at program start."""
    logging.basicConfig(
        level=level.upper(),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )
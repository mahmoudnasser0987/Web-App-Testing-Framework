"""
Logger configuration for the test framework.

Sets up structured logging with both console and file output
for easy debugging and CI/CD integration.
"""

import logging

from config.settings import PathConfig


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """
    Configure framework-wide logging (console only).

    File output is owned by pytest via pytest_configure in conftest.py,
    which sets config.option.log_file to a timestamped path before any
    fixture or test runs. This avoids the empty-log-file bug caused by
    log_cli competing with a manually added FileHandler.

    Args:
        level: Logging level (default: INFO).

    Returns:
        Configured root logger.
    """
    PathConfig.ensure_dirs()

    logger = logging.getLogger()
    logger.setLevel(level)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    ))

    # Only add if not already present (pytest's log_cli adds one before fixtures)
    already_has_console = any(
        isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
        for h in logger.handlers
    )
    if not already_has_console:
        logger.addHandler(console_handler)

    return logger

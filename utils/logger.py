"""
utils/logger.py

Centralized logging configuration for the application. Provides a single
`get_logger` factory so every module logs consistently to both a rotating
file and (optionally) a Rich-formatted console handler.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from rich.logging import RichHandler

from config import LOG_FILE, LOG_LEVEL

_LOGGERS_CONFIGURED: set[str] = set()


def get_logger(name: str = "copywriter_app") -> logging.Logger:
    """
    Return a configured logger instance.

    The first time a given logger name is requested, handlers are attached
    (a rotating file handler + a Rich console handler). Subsequent calls
    return the same configured logger without duplicating handlers.

    Args:
        name: Logger name, typically __name__ of the calling module.

    Returns:
        A ready-to-use `logging.Logger` instance.
    """
    logger = logging.getLogger(name)

    if name in _LOGGERS_CONFIGURED:
        return logger

    logger.setLevel(LOG_LEVEL)
    logger.propagate = False

    # Rotating file handler: keeps logs bounded in size across restarts.
    log_path = Path(LOG_FILE)
    file_handler = RotatingFileHandler(
        log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_formatter)

    # Rich console handler: pretty, readable terminal output during dev.
    console_handler = RichHandler(rich_tracebacks=True, show_path=False)
    console_handler.setLevel(LOG_LEVEL)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    _LOGGERS_CONFIGURED.add(name)
    return logger
